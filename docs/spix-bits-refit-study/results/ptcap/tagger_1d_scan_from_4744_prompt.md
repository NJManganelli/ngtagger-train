# Upward one-parameter scan from 4/7/4/4 in the jet tagger, prompt collection

Updated 2026-11-18 04:37 (machine clock, CST). 6 of 14 points done.

Asked by the physicist: "now add 1D scans from 4/7/4/4 (7 bits y), since that is the most important optimum we now have": each of x, alpha, beta
scanned upward alone with y held at 7 bits. Each point raises one output of the SmartPixels cluster and leaves the
other three at exactly the 4/7/4/4 settings (bits for x / y / alpha / beta; "float" = that output unquantized). Recipe as
the first pass (`tagger_first_pass_prompt.md`): prompt parametrization, track-quality heads retrained on the scenario's own
tracks of the enlarged sample, candidates re-encoded, slim tagger tier TTbar (8,500 common events, 1,693 test), 10 trials + 10
more where fewer than three are kept, best three averaged, working point = each tagger's own light-jet fake rate.
Entries: value (change ± error); the change is against the reference named in the table title, on the same test events with
the same bootstrap replicates; error = paired event bootstrap ⊕ trial spread of both. "short" = fewer than three kept
trials after the top-up: not quoted. Reference values: "unquantized, no cluster limit" and 4/4/4/4 in the first-pass file, 4/7/4/4
in `tagger_1d_scan_prompt.md`.
SmartPixels angles are placeholders: no design conclusion.

## b efficiency at the 10 % light-jet fake rate, input set "candidates only", change against unquantized, no cluster limit

| scenario (x/y/alpha/beta bits) | AAAA | AAAI | IAAA |
|---|---|---|---|
| 5/7/4/4 (`y7_up_x_5b`) | not run yet | not run yet | not run yet |
| 6/7/4/4 (`y7_up_x_6b`) | 0.685 (-0.030 ± 0.017) | 0.703 (-0.000 ± 0.016) | 0.572 (-0.035 ± 0.015) |
| 7/7/4/4 (`y7_up_x_7b`) | not run yet | not run yet | not run yet |
| 8/7/4/4 (`y7_up_x_8b`) | not run yet | not run yet | not run yet |
| 9/7/4/4 (`y7_up_x_9b`) | not run yet | not run yet | not run yet |
| float/7/4/4 (`y7_up_x_float`) | 0.685 (-0.029 ± 0.017) | 0.694 (-0.010 ± 0.013) | 0.593 (-0.014 ± 0.016) |
| 4/7/4/5 (`y7_up_beta_5b`) | not run yet | not run yet | not run yet |
| 4/7/4/6 (`y7_up_beta_6b`) | 0.693 (-0.022 ± 0.022) | 0.698 (-0.006 ± 0.013) | 0.587 (-0.020 ± 0.017) |
| 4/7/4/7 (`y7_up_beta_7b`) | not run yet | not run yet | not run yet |
| 4/7/4/float (`y7_up_beta_float`) | 0.680 (-0.034 ± 0.017) | 0.681 (-0.022 ± 0.024) | 0.581 (-0.026 ± 0.018) |
| 4/7/5/4 (`y7_up_alpha_5b`) | not run yet | not run yet | not run yet |
| 4/7/6/4 (`y7_up_alpha_6b`) | 0.679 (-0.036 ± 0.015) | 0.668 (-0.036 ± 0.033) | 0.583 (-0.025 ± 0.022) |
| 4/7/7/4 (`y7_up_alpha_7b`) | not run yet | not run yet | not run yet |
| 4/7/float/4 (`y7_up_alpha_float`) | 0.695 (-0.019 ± 0.017) | 0.698 (-0.005 ± 0.017) | 0.580 (-0.028 ± 0.018) |

## b efficiency at the 10 % light-jet fake rate, input set "candidates + track-quality heads", change against unquantized, no cluster limit

| scenario (x/y/alpha/beta bits) | AAAA | AAAI | IAAA |
|---|---|---|---|
| 5/7/4/4 (`y7_up_x_5b`) | not run yet | not run yet | not run yet |
| 6/7/4/4 (`y7_up_x_6b`) | not run | not run | not run |
| 7/7/4/4 (`y7_up_x_7b`) | not run yet | not run yet | not run yet |
| 8/7/4/4 (`y7_up_x_8b`) | not run yet | not run yet | not run yet |
| 9/7/4/4 (`y7_up_x_9b`) | not run yet | not run yet | not run yet |
| float/7/4/4 (`y7_up_x_float`) | not run | not run | not run |
| 4/7/4/5 (`y7_up_beta_5b`) | not run yet | not run yet | not run yet |
| 4/7/4/6 (`y7_up_beta_6b`) | not run | not run | not run |
| 4/7/4/7 (`y7_up_beta_7b`) | not run yet | not run yet | not run yet |
| 4/7/4/float (`y7_up_beta_float`) | not run | not run | not run |
| 4/7/5/4 (`y7_up_alpha_5b`) | not run yet | not run yet | not run yet |
| 4/7/6/4 (`y7_up_alpha_6b`) | not run | not run | not run |
| 4/7/7/4 (`y7_up_alpha_7b`) | not run yet | not run yet | not run yet |
| 4/7/float/4 (`y7_up_alpha_float`) | not run | not run | not run |

## b efficiency at the 10 % light-jet fake rate, input set "+ track quantities", change against unquantized, no cluster limit

| scenario (x/y/alpha/beta bits) | AAAA | AAAI | IAAA |
|---|---|---|---|
| 5/7/4/4 (`y7_up_x_5b`) | not run yet | not run yet | not run yet |
| 6/7/4/4 (`y7_up_x_6b`) | 0.746 (-0.025 ± 0.021) | 0.740 (-0.039 ± 0.059) | 0.646 (-0.027 ± 0.025) |
| 7/7/4/4 (`y7_up_x_7b`) | not run yet | not run yet | not run yet |
| 8/7/4/4 (`y7_up_x_8b`) | not run yet | not run yet | not run yet |
| 9/7/4/4 (`y7_up_x_9b`) | not run yet | not run yet | not run yet |
| float/7/4/4 (`y7_up_x_float`) | 0.751 (-0.020 ± 0.029) | 0.736 (-0.043 ± 0.022) | 0.671 (-0.002 ± 0.017) |
| 4/7/4/5 (`y7_up_beta_5b`) | not run yet | not run yet | not run yet |
| 4/7/4/6 (`y7_up_beta_6b`) | 0.768 (-0.003 ± 0.037) | 0.722 (-0.057 ± 0.063) | 0.656 (-0.018 ± 0.020) |
| 4/7/4/7 (`y7_up_beta_7b`) | not run yet | not run yet | not run yet |
| 4/7/4/float (`y7_up_beta_float`) | 0.747 (-0.025 ± 0.021) | 0.742 (-0.036 ± 0.034) | 0.656 (-0.018 ± 0.019) |
| 4/7/5/4 (`y7_up_alpha_5b`) | not run yet | not run yet | not run yet |
| 4/7/6/4 (`y7_up_alpha_6b`) | 0.743 (-0.029 ± 0.023) | 0.746 (-0.032 ± 0.016) | 0.623 (-0.051 ± 0.028) |
| 4/7/7/4 (`y7_up_alpha_7b`) | not run yet | not run yet | not run yet |
| 4/7/float/4 (`y7_up_alpha_float`) | 0.749 (-0.022 ± 0.023) | 0.732 (-0.047 ± 0.017) | 0.642 (-0.031 ± 0.024) |

## b efficiency at the 10 % light-jet fake rate, input set "+ track quantities and track-quality heads", change against unquantized, no cluster limit

| scenario (x/y/alpha/beta bits) | AAAA | AAAI | IAAA |
|---|---|---|---|
| 5/7/4/4 (`y7_up_x_5b`) | not run yet | not run yet | not run yet |
| 6/7/4/4 (`y7_up_x_6b`) | 0.755 (-0.008 ± 0.016) | 0.764 (-0.011 ± 0.015) | 0.665 (-0.011 ± 0.018) |
| 7/7/4/4 (`y7_up_x_7b`) | not run yet | not run yet | not run yet |
| 8/7/4/4 (`y7_up_x_8b`) | not run yet | not run yet | not run yet |
| 9/7/4/4 (`y7_up_x_9b`) | not run yet | not run yet | not run yet |
| float/7/4/4 (`y7_up_x_float`) | 0.740 (-0.023 ± 0.016) | 0.744 (-0.032 ± 0.014) | 0.639 (-0.036 ± 0.025) |
| 4/7/4/5 (`y7_up_beta_5b`) | not run yet | not run yet | not run yet |
| 4/7/4/6 (`y7_up_beta_6b`) | 0.749 (-0.015 ± 0.019) | 0.752 (-0.024 ± 0.011) | 0.646 (-0.030 ± 0.019) |
| 4/7/4/7 (`y7_up_beta_7b`) | not run yet | not run yet | not run yet |
| 4/7/4/float (`y7_up_beta_float`) | 0.738 (-0.025 ± 0.017) | 0.758 (-0.018 ± 0.010) | 0.658 (-0.017 ± 0.021) |
| 4/7/5/4 (`y7_up_alpha_5b`) | not run yet | not run yet | not run yet |
| 4/7/6/4 (`y7_up_alpha_6b`) | 0.741 (-0.022 ± 0.016) | 0.760 (-0.016 ± 0.011) | 0.660 (-0.016 ± 0.017) |
| 4/7/7/4 (`y7_up_alpha_7b`) | not run yet | not run yet | not run yet |
| 4/7/float/4 (`y7_up_alpha_float`) | 0.755 (-0.008 ± 0.017) | 0.744 (-0.032 ± 0.011) | 0.663 (-0.012 ± 0.019) |

## b efficiency at the 10 % light-jet fake rate, input set "candidates only", change against 4/7/4/4

| scenario (x/y/alpha/beta bits) | AAAA | AAAI | IAAA |
|---|---|---|---|
| 5/7/4/4 (`y7_up_x_5b`) | not run yet | not run yet | not run yet |
| 6/7/4/4 (`y7_up_x_6b`) | 0.685 (-0.009 ± 0.019) | 0.703 (+0.027 ± 0.018) | 0.572 (-0.013 ± 0.015) |
| 7/7/4/4 (`y7_up_x_7b`) | not run yet | not run yet | not run yet |
| 8/7/4/4 (`y7_up_x_8b`) | not run yet | not run yet | not run yet |
| 9/7/4/4 (`y7_up_x_9b`) | not run yet | not run yet | not run yet |
| float/7/4/4 (`y7_up_x_float`) | 0.685 (-0.009 ± 0.019) | 0.694 (+0.017 ± 0.017) | 0.593 (+0.008 ± 0.016) |
| 4/7/4/5 (`y7_up_beta_5b`) | not run yet | not run yet | not run yet |
| 4/7/4/6 (`y7_up_beta_6b`) | 0.693 (-0.001 ± 0.023) | 0.698 (+0.021 ± 0.016) | 0.587 (+0.002 ± 0.016) |
| 4/7/4/7 (`y7_up_beta_7b`) | not run yet | not run yet | not run yet |
| 4/7/4/float (`y7_up_beta_float`) | 0.680 (-0.014 ± 0.019) | 0.681 (+0.005 ± 0.025) | 0.581 (-0.004 ± 0.017) |
| 4/7/5/4 (`y7_up_alpha_5b`) | not run yet | not run yet | not run yet |
| 4/7/6/4 (`y7_up_alpha_6b`) | 0.679 (-0.015 ± 0.017) | 0.668 (-0.009 ± 0.033) | 0.583 (-0.002 ± 0.021) |
| 4/7/7/4 (`y7_up_alpha_7b`) | not run yet | not run yet | not run yet |
| 4/7/float/4 (`y7_up_alpha_float`) | 0.695 (+0.001 ± 0.019) | 0.698 (+0.022 ± 0.019) | 0.580 (-0.006 ± 0.017) |

## b efficiency at the 10 % light-jet fake rate, input set "candidates + track-quality heads", change against 4/7/4/4

| scenario (x/y/alpha/beta bits) | AAAA | AAAI | IAAA |
|---|---|---|---|
| 5/7/4/4 (`y7_up_x_5b`) | not run yet | not run yet | not run yet |
| 6/7/4/4 (`y7_up_x_6b`) | not run | not run | not run |
| 7/7/4/4 (`y7_up_x_7b`) | not run yet | not run yet | not run yet |
| 8/7/4/4 (`y7_up_x_8b`) | not run yet | not run yet | not run yet |
| 9/7/4/4 (`y7_up_x_9b`) | not run yet | not run yet | not run yet |
| float/7/4/4 (`y7_up_x_float`) | not run | not run | not run |
| 4/7/4/5 (`y7_up_beta_5b`) | not run yet | not run yet | not run yet |
| 4/7/4/6 (`y7_up_beta_6b`) | not run | not run | not run |
| 4/7/4/7 (`y7_up_beta_7b`) | not run yet | not run yet | not run yet |
| 4/7/4/float (`y7_up_beta_float`) | not run | not run | not run |
| 4/7/5/4 (`y7_up_alpha_5b`) | not run yet | not run yet | not run yet |
| 4/7/6/4 (`y7_up_alpha_6b`) | not run | not run | not run |
| 4/7/7/4 (`y7_up_alpha_7b`) | not run yet | not run yet | not run yet |
| 4/7/float/4 (`y7_up_alpha_float`) | not run | not run | not run |

## b efficiency at the 10 % light-jet fake rate, input set "+ track quantities", change against 4/7/4/4

| scenario (x/y/alpha/beta bits) | AAAA | AAAI | IAAA |
|---|---|---|---|
| 5/7/4/4 (`y7_up_x_5b`) | not run yet | not run yet | not run yet |
| 6/7/4/4 (`y7_up_x_6b`) | 0.746 (-0.018 ± 0.027) | 0.740 (+0.019 ± 0.060) | 0.646 (-0.006 ± 0.032) |
| 7/7/4/4 (`y7_up_x_7b`) | not run yet | not run yet | not run yet |
| 8/7/4/4 (`y7_up_x_8b`) | not run yet | not run yet | not run yet |
| 9/7/4/4 (`y7_up_x_9b`) | not run yet | not run yet | not run yet |
| float/7/4/4 (`y7_up_x_float`) | 0.751 (-0.013 ± 0.034) | 0.736 (+0.015 ± 0.024) | 0.671 (+0.019 ± 0.027) |
| 4/7/4/5 (`y7_up_beta_5b`) | not run yet | not run yet | not run yet |
| 4/7/4/6 (`y7_up_beta_6b`) | 0.768 (+0.004 ± 0.041) | 0.722 (+0.001 ± 0.064) | 0.656 (+0.003 ± 0.029) |
| 4/7/4/7 (`y7_up_beta_7b`) | not run yet | not run yet | not run yet |
| 4/7/4/float (`y7_up_beta_float`) | 0.747 (-0.017 ± 0.026) | 0.742 (+0.022 ± 0.035) | 0.656 (+0.003 ± 0.028) |
| 4/7/5/4 (`y7_up_alpha_5b`) | not run yet | not run yet | not run yet |
| 4/7/6/4 (`y7_up_alpha_6b`) | 0.743 (-0.022 ± 0.028) | 0.746 (+0.026 ± 0.019) | 0.623 (-0.030 ± 0.034) |
| 4/7/7/4 (`y7_up_alpha_7b`) | not run yet | not run yet | not run yet |
| 4/7/float/4 (`y7_up_alpha_float`) | 0.749 (-0.015 ± 0.028) | 0.732 (+0.011 ± 0.020) | 0.642 (-0.011 ± 0.031) |

## b efficiency at the 10 % light-jet fake rate, input set "+ track quantities and track-quality heads", change against 4/7/4/4

| scenario (x/y/alpha/beta bits) | AAAA | AAAI | IAAA |
|---|---|---|---|
| 5/7/4/4 (`y7_up_x_5b`) | not run yet | not run yet | not run yet |
| 6/7/4/4 (`y7_up_x_6b`) | 0.755 (+0.001 ± 0.016) | 0.764 (+0.013 ± 0.016) | 0.665 (+0.012 ± 0.029) |
| 7/7/4/4 (`y7_up_x_7b`) | not run yet | not run yet | not run yet |
| 8/7/4/4 (`y7_up_x_8b`) | not run yet | not run yet | not run yet |
| 9/7/4/4 (`y7_up_x_9b`) | not run yet | not run yet | not run yet |
| float/7/4/4 (`y7_up_x_float`) | 0.740 (-0.015 ± 0.016) | 0.744 (-0.007 ± 0.014) | 0.639 (-0.014 ± 0.033) |
| 4/7/4/5 (`y7_up_beta_5b`) | not run yet | not run yet | not run yet |
| 4/7/4/6 (`y7_up_beta_6b`) | 0.749 (-0.006 ± 0.019) | 0.752 (+0.000 ± 0.011) | 0.646 (-0.007 ± 0.029) |
| 4/7/4/7 (`y7_up_beta_7b`) | not run yet | not run yet | not run yet |
| 4/7/4/float (`y7_up_beta_float`) | 0.738 (-0.016 ± 0.017) | 0.758 (+0.007 ± 0.010) | 0.658 (+0.005 ± 0.030) |
| 4/7/5/4 (`y7_up_alpha_5b`) | not run yet | not run yet | not run yet |
| 4/7/6/4 (`y7_up_alpha_6b`) | 0.741 (-0.013 ± 0.016) | 0.760 (+0.009 ± 0.011) | 0.660 (+0.007 ± 0.028) |
| 4/7/7/4 (`y7_up_alpha_7b`) | not run yet | not run yet | not run yet |
| 4/7/float/4 (`y7_up_alpha_float`) | 0.755 (+0.000 ± 0.017) | 0.744 (-0.007 ± 0.011) | 0.663 (+0.010 ± 0.029) |

## b efficiency at the 10 % light-jet fake rate, input set "candidates only", change against 4/4/4/4

| scenario (x/y/alpha/beta bits) | AAAA | AAAI | IAAA |
|---|---|---|---|
| 5/7/4/4 (`y7_up_x_5b`) | not run yet | not run yet | not run yet |
| 6/7/4/4 (`y7_up_x_6b`) | 0.685 (+0.132 ± 0.037) | 0.703 (+0.162 ± 0.023) | 0.572 (+0.108 ± 0.022) |
| 7/7/4/4 (`y7_up_x_7b`) | not run yet | not run yet | not run yet |
| 8/7/4/4 (`y7_up_x_8b`) | not run yet | not run yet | not run yet |
| 9/7/4/4 (`y7_up_x_9b`) | not run yet | not run yet | not run yet |
| float/7/4/4 (`y7_up_x_float`) | 0.685 (+0.132 ± 0.037) | 0.694 (+0.153 ± 0.021) | 0.593 (+0.129 ± 0.023) |
| 4/7/4/5 (`y7_up_beta_5b`) | not run yet | not run yet | not run yet |
| 4/7/4/6 (`y7_up_beta_6b`) | 0.693 (+0.139 ± 0.039) | 0.698 (+0.157 ± 0.021) | 0.587 (+0.122 ± 0.023) |
| 4/7/4/7 (`y7_up_beta_7b`) | not run yet | not run yet | not run yet |
| 4/7/4/float (`y7_up_beta_float`) | 0.680 (+0.127 ± 0.037) | 0.681 (+0.140 ± 0.029) | 0.581 (+0.117 ± 0.024) |
| 4/7/5/4 (`y7_up_alpha_5b`) | not run yet | not run yet | not run yet |
| 4/7/6/4 (`y7_up_alpha_6b`) | 0.679 (+0.125 ± 0.036) | 0.668 (+0.127 ± 0.036) | 0.583 (+0.118 ± 0.027) |
| 4/7/7/4 (`y7_up_alpha_7b`) | not run yet | not run yet | not run yet |
| 4/7/float/4 (`y7_up_alpha_float`) | 0.695 (+0.142 ± 0.037) | 0.698 (+0.157 ± 0.024) | 0.580 (+0.115 ± 0.025) |

## b efficiency at the 10 % light-jet fake rate, input set "candidates + track-quality heads", change against 4/4/4/4

| scenario (x/y/alpha/beta bits) | AAAA | AAAI | IAAA |
|---|---|---|---|
| 5/7/4/4 (`y7_up_x_5b`) | not run yet | not run yet | not run yet |
| 6/7/4/4 (`y7_up_x_6b`) | not run | not run | not run |
| 7/7/4/4 (`y7_up_x_7b`) | not run yet | not run yet | not run yet |
| 8/7/4/4 (`y7_up_x_8b`) | not run yet | not run yet | not run yet |
| 9/7/4/4 (`y7_up_x_9b`) | not run yet | not run yet | not run yet |
| float/7/4/4 (`y7_up_x_float`) | not run | not run | not run |
| 4/7/4/5 (`y7_up_beta_5b`) | not run yet | not run yet | not run yet |
| 4/7/4/6 (`y7_up_beta_6b`) | not run | not run | not run |
| 4/7/4/7 (`y7_up_beta_7b`) | not run yet | not run yet | not run yet |
| 4/7/4/float (`y7_up_beta_float`) | not run | not run | not run |
| 4/7/5/4 (`y7_up_alpha_5b`) | not run yet | not run yet | not run yet |
| 4/7/6/4 (`y7_up_alpha_6b`) | not run | not run | not run |
| 4/7/7/4 (`y7_up_alpha_7b`) | not run yet | not run yet | not run yet |
| 4/7/float/4 (`y7_up_alpha_float`) | not run | not run | not run |

## b efficiency at the 10 % light-jet fake rate, input set "+ track quantities", change against 4/4/4/4

| scenario (x/y/alpha/beta bits) | AAAA | AAAI | IAAA |
|---|---|---|---|
| 5/7/4/4 (`y7_up_x_5b`) | not run yet | not run yet | not run yet |
| 6/7/4/4 (`y7_up_x_6b`) | 0.746 (+0.126 ± 0.036) | 0.740 (+0.148 ± 0.069) | 0.646 (+0.070 ± 0.032) |
| 7/7/4/4 (`y7_up_x_7b`) | not run yet | not run yet | not run yet |
| 8/7/4/4 (`y7_up_x_8b`) | not run yet | not run yet | not run yet |
| 9/7/4/4 (`y7_up_x_9b`) | not run yet | not run yet | not run yet |
| float/7/4/4 (`y7_up_x_float`) | 0.751 (+0.131 ± 0.042) | 0.736 (+0.143 ± 0.042) | 0.671 (+0.095 ± 0.025) |
| 4/7/4/5 (`y7_up_beta_5b`) | not run yet | not run yet | not run yet |
| 4/7/4/6 (`y7_up_beta_6b`) | 0.768 (+0.148 ± 0.047) | 0.722 (+0.130 ± 0.073) | 0.656 (+0.079 ± 0.028) |
| 4/7/4/7 (`y7_up_beta_7b`) | not run yet | not run yet | not run yet |
| 4/7/4/float (`y7_up_beta_float`) | 0.747 (+0.127 ± 0.036) | 0.742 (+0.150 ± 0.050) | 0.656 (+0.079 ± 0.027) |
| 4/7/5/4 (`y7_up_alpha_5b`) | not run yet | not run yet | not run yet |
| 4/7/6/4 (`y7_up_alpha_6b`) | 0.743 (+0.122 ± 0.037) | 0.746 (+0.154 ± 0.040) | 0.623 (+0.046 ± 0.033) |
| 4/7/7/4 (`y7_up_alpha_7b`) | not run yet | not run yet | not run yet |
| 4/7/float/4 (`y7_up_alpha_float`) | 0.749 (+0.129 ± 0.037) | 0.732 (+0.140 ± 0.040) | 0.642 (+0.066 ± 0.031) |

## b efficiency at the 10 % light-jet fake rate, input set "+ track quantities and track-quality heads", change against 4/4/4/4

| scenario (x/y/alpha/beta bits) | AAAA | AAAI | IAAA |
|---|---|---|---|
| 5/7/4/4 (`y7_up_x_5b`) | not run yet | not run yet | not run yet |
| 6/7/4/4 (`y7_up_x_6b`) | 0.755 (+0.121 ± 0.021) | 0.764 (+0.122 ± 0.022) | 0.665 (+0.079 ± 0.045) |
| 7/7/4/4 (`y7_up_x_7b`) | not run yet | not run yet | not run yet |
| 8/7/4/4 (`y7_up_x_8b`) | not run yet | not run yet | not run yet |
| 9/7/4/4 (`y7_up_x_9b`) | not run yet | not run yet | not run yet |
| float/7/4/4 (`y7_up_x_float`) | 0.740 (+0.105 ± 0.021) | 0.744 (+0.102 ± 0.021) | 0.639 (+0.053 ± 0.048) |
| 4/7/4/5 (`y7_up_beta_5b`) | not run yet | not run yet | not run yet |
| 4/7/4/6 (`y7_up_beta_6b`) | 0.749 (+0.114 ± 0.024) | 0.752 (+0.109 ± 0.019) | 0.646 (+0.060 ± 0.046) |
| 4/7/4/7 (`y7_up_beta_7b`) | not run yet | not run yet | not run yet |
| 4/7/4/float (`y7_up_beta_float`) | 0.738 (+0.103 ± 0.022) | 0.758 (+0.116 ± 0.019) | 0.658 (+0.072 ± 0.046) |
| 4/7/5/4 (`y7_up_alpha_5b`) | not run yet | not run yet | not run yet |
| 4/7/6/4 (`y7_up_alpha_6b`) | 0.741 (+0.107 ± 0.022) | 0.760 (+0.117 ± 0.019) | 0.660 (+0.074 ± 0.045) |
| 4/7/7/4 (`y7_up_alpha_7b`) | not run yet | not run yet | not run yet |
| 4/7/float/4 (`y7_up_alpha_float`) | 0.755 (+0.120 ± 0.022) | 0.744 (+0.101 ± 0.019) | 0.663 (+0.077 ± 0.045) |

## b efficiency at the 1 % light-jet fake rate, input set "+ track quantities", change against unquantized, no cluster limit

| scenario (x/y/alpha/beta bits) | AAAA | AAAI | IAAA |
|---|---|---|---|
| 5/7/4/4 (`y7_up_x_5b`) | not run yet | not run yet | not run yet |
| 6/7/4/4 (`y7_up_x_6b`) | 0.468 (-0.019 ± 0.086) | 0.440 (-0.080 ± 0.111) | 0.346 (-0.038 ± 0.033) |
| 7/7/4/4 (`y7_up_x_7b`) | not run yet | not run yet | not run yet |
| 8/7/4/4 (`y7_up_x_8b`) | not run yet | not run yet | not run yet |
| 9/7/4/4 (`y7_up_x_9b`) | not run yet | not run yet | not run yet |
| float/7/4/4 (`y7_up_x_float`) | 0.469 (-0.018 ± 0.060) | 0.421 (-0.098 ± 0.048) | 0.367 (-0.017 ± 0.030) |
| 4/7/4/5 (`y7_up_beta_5b`) | not run yet | not run yet | not run yet |
| 4/7/4/6 (`y7_up_beta_6b`) | 0.490 (+0.004 ± 0.063) | 0.416 (-0.103 ± 0.093) | 0.385 (+0.000 ± 0.030) |
| 4/7/4/7 (`y7_up_beta_7b`) | not run yet | not run yet | not run yet |
| 4/7/4/float (`y7_up_beta_float`) | 0.463 (-0.024 ± 0.056) | 0.479 (-0.041 ± 0.053) | 0.320 (-0.065 ± 0.044) |
| 4/7/5/4 (`y7_up_alpha_5b`) | not run yet | not run yet | not run yet |
| 4/7/6/4 (`y7_up_alpha_6b`) | 0.511 (+0.025 ± 0.055) | 0.460 (-0.059 ± 0.040) | 0.300 (-0.085 ± 0.037) |
| 4/7/7/4 (`y7_up_alpha_7b`) | not run yet | not run yet | not run yet |
| 4/7/float/4 (`y7_up_alpha_float`) | 0.485 (-0.002 ± 0.057) | 0.464 (-0.055 ± 0.042) | 0.341 (-0.043 ± 0.035) |

## b efficiency at the 1 % light-jet fake rate, input set "+ track quantities", change against 4/7/4/4

| scenario (x/y/alpha/beta bits) | AAAA | AAAI | IAAA |
|---|---|---|---|
| 5/7/4/4 (`y7_up_x_5b`) | not run yet | not run yet | not run yet |
| 6/7/4/4 (`y7_up_x_6b`) | 0.468 (-0.041 ± 0.078) | 0.440 (+0.012 ± 0.113) | 0.346 (+0.011 ± 0.038) |
| 7/7/4/4 (`y7_up_x_7b`) | not run yet | not run yet | not run yet |
| 8/7/4/4 (`y7_up_x_8b`) | not run yet | not run yet | not run yet |
| 9/7/4/4 (`y7_up_x_9b`) | not run yet | not run yet | not run yet |
| float/7/4/4 (`y7_up_x_float`) | 0.469 (-0.039 ± 0.047) | 0.421 (-0.006 ± 0.052) | 0.367 (+0.032 ± 0.034) |
| 4/7/4/5 (`y7_up_beta_5b`) | not run yet | not run yet | not run yet |
| 4/7/4/6 (`y7_up_beta_6b`) | 0.490 (-0.018 ± 0.052) | 0.416 (-0.011 ± 0.095) | 0.385 (+0.050 ± 0.035) |
| 4/7/4/7 (`y7_up_beta_7b`) | not run yet | not run yet | not run yet |
| 4/7/4/float (`y7_up_beta_float`) | 0.463 (-0.045 ± 0.042) | 0.479 (+0.052 ± 0.057) | 0.320 (-0.016 ± 0.046) |
| 4/7/5/4 (`y7_up_alpha_5b`) | not run yet | not run yet | not run yet |
| 4/7/6/4 (`y7_up_alpha_6b`) | 0.511 (+0.003 ± 0.039) | 0.460 (+0.033 ± 0.044) | 0.300 (-0.035 ± 0.041) |
| 4/7/7/4 (`y7_up_alpha_7b`) | not run yet | not run yet | not run yet |
| 4/7/float/4 (`y7_up_alpha_float`) | 0.485 (-0.023 ± 0.046) | 0.464 (+0.037 ± 0.046) | 0.341 (+0.006 ± 0.038) |

## b efficiency at the 1 % light-jet fake rate, input set "+ track quantities", change against 4/4/4/4

| scenario (x/y/alpha/beta bits) | AAAA | AAAI | IAAA |
|---|---|---|---|
| 5/7/4/4 (`y7_up_x_5b`) | not run yet | not run yet | not run yet |
| 6/7/4/4 (`y7_up_x_6b`) | 0.468 (+0.186 ± 0.081) | 0.440 (+0.168 ± 0.121) | 0.346 (+0.061 ± 0.032) |
| 7/7/4/4 (`y7_up_x_7b`) | not run yet | not run yet | not run yet |
| 8/7/4/4 (`y7_up_x_8b`) | not run yet | not run yet | not run yet |
| 9/7/4/4 (`y7_up_x_9b`) | not run yet | not run yet | not run yet |
| float/7/4/4 (`y7_up_x_float`) | 0.469 (+0.187 ± 0.051) | 0.421 (+0.149 ± 0.067) | 0.367 (+0.082 ± 0.028) |
| 4/7/4/5 (`y7_up_beta_5b`) | not run yet | not run yet | not run yet |
| 4/7/4/6 (`y7_up_beta_6b`) | 0.490 (+0.209 ± 0.056) | 0.416 (+0.145 ± 0.105) | 0.385 (+0.100 ± 0.026) |
| 4/7/4/7 (`y7_up_beta_7b`) | not run yet | not run yet | not run yet |
| 4/7/4/float (`y7_up_beta_float`) | 0.463 (+0.181 ± 0.047) | 0.479 (+0.207 ± 0.070) | 0.320 (+0.034 ± 0.043) |
| 4/7/5/4 (`y7_up_alpha_5b`) | not run yet | not run yet | not run yet |
| 4/7/6/4 (`y7_up_alpha_6b`) | 0.511 (+0.230 ± 0.044) | 0.460 (+0.189 ± 0.062) | 0.300 (+0.015 ± 0.036) |
| 4/7/7/4 (`y7_up_alpha_7b`) | not run yet | not run yet | not run yet |
| 4/7/float/4 (`y7_up_alpha_float`) | 0.485 (+0.203 ± 0.053) | 0.464 (+0.193 ± 0.063) | 0.341 (+0.056 ± 0.032) |

## b-against-light AUC, input set "+ track quantities", change against unquantized, no cluster limit

| scenario (x/y/alpha/beta bits) | AAAA | AAAI | IAAA |
|---|---|---|---|
| 5/7/4/4 (`y7_up_x_5b`) | not run yet | not run yet | not run yet |
| 6/7/4/4 (`y7_up_x_6b`) | 0.892 (-0.014 ± 0.012) | 0.890 (-0.017 ± 0.019) | 0.846 (-0.016 ± 0.015) |
| 7/7/4/4 (`y7_up_x_7b`) | not run yet | not run yet | not run yet |
| 8/7/4/4 (`y7_up_x_8b`) | not run yet | not run yet | not run yet |
| 9/7/4/4 (`y7_up_x_9b`) | not run yet | not run yet | not run yet |
| float/7/4/4 (`y7_up_x_float`) | 0.896 (-0.010 ± 0.014) | 0.887 (-0.019 ± 0.007) | 0.864 (+0.002 ± 0.006) |
| 4/7/4/5 (`y7_up_beta_5b`) | not run yet | not run yet | not run yet |
| 4/7/4/6 (`y7_up_beta_6b`) | 0.904 (-0.002 ± 0.020) | 0.885 (-0.022 ± 0.033) | 0.852 (-0.009 ± 0.009) |
| 4/7/4/7 (`y7_up_beta_7b`) | not run yet | not run yet | not run yet |
| 4/7/4/float (`y7_up_beta_float`) | 0.888 (-0.018 ± 0.011) | 0.890 (-0.017 ± 0.015) | 0.854 (-0.007 ± 0.011) |
| 4/7/5/4 (`y7_up_alpha_5b`) | not run yet | not run yet | not run yet |
| 4/7/6/4 (`y7_up_alpha_6b`) | 0.893 (-0.013 ± 0.011) | 0.893 (-0.014 ± 0.006) | 0.841 (-0.020 ± 0.015) |
| 4/7/7/4 (`y7_up_alpha_7b`) | not run yet | not run yet | not run yet |
| 4/7/float/4 (`y7_up_alpha_float`) | 0.894 (-0.012 ± 0.011) | 0.886 (-0.021 ± 0.006) | 0.843 (-0.019 ± 0.010) |

## b-against-light AUC, input set "+ track quantities", change against 4/7/4/4

| scenario (x/y/alpha/beta bits) | AAAA | AAAI | IAAA |
|---|---|---|---|
| 5/7/4/4 (`y7_up_x_5b`) | not run yet | not run yet | not run yet |
| 6/7/4/4 (`y7_up_x_6b`) | 0.892 (-0.009 ± 0.012) | 0.890 (+0.001 ± 0.019) | 0.846 (-0.004 ± 0.019) |
| 7/7/4/4 (`y7_up_x_7b`) | not run yet | not run yet | not run yet |
| 8/7/4/4 (`y7_up_x_8b`) | not run yet | not run yet | not run yet |
| 9/7/4/4 (`y7_up_x_9b`) | not run yet | not run yet | not run yet |
| float/7/4/4 (`y7_up_x_float`) | 0.896 (-0.006 ± 0.015) | 0.887 (-0.002 ± 0.007) | 0.864 (+0.014 ± 0.013) |
| 4/7/4/5 (`y7_up_beta_5b`) | not run yet | not run yet | not run yet |
| 4/7/4/6 (`y7_up_beta_6b`) | 0.904 (+0.003 ± 0.020) | 0.885 (-0.004 ± 0.033) | 0.852 (+0.003 ± 0.015) |
| 4/7/4/7 (`y7_up_beta_7b`) | not run yet | not run yet | not run yet |
| 4/7/4/float (`y7_up_beta_float`) | 0.888 (-0.013 ± 0.012) | 0.890 (+0.001 ± 0.015) | 0.854 (+0.005 ± 0.016) |
| 4/7/5/4 (`y7_up_alpha_5b`) | not run yet | not run yet | not run yet |
| 4/7/6/4 (`y7_up_alpha_6b`) | 0.893 (-0.009 ± 0.012) | 0.893 (+0.004 ± 0.007) | 0.841 (-0.008 ± 0.019) |
| 4/7/7/4 (`y7_up_alpha_7b`) | not run yet | not run yet | not run yet |
| 4/7/float/4 (`y7_up_alpha_float`) | 0.894 (-0.007 ± 0.012) | 0.886 (-0.003 ± 0.006) | 0.843 (-0.007 ± 0.015) |

## b-against-light AUC, input set "+ track quantities", change against 4/4/4/4

| scenario (x/y/alpha/beta bits) | AAAA | AAAI | IAAA |
|---|---|---|---|
| 5/7/4/4 (`y7_up_x_5b`) | not run yet | not run yet | not run yet |
| 6/7/4/4 (`y7_up_x_6b`) | 0.892 (+0.051 ± 0.017) | 0.890 (+0.061 ± 0.021) | 0.846 (+0.028 ± 0.018) |
| 7/7/4/4 (`y7_up_x_7b`) | not run yet | not run yet | not run yet |
| 8/7/4/4 (`y7_up_x_8b`) | not run yet | not run yet | not run yet |
| 9/7/4/4 (`y7_up_x_9b`) | not run yet | not run yet | not run yet |
| float/7/4/4 (`y7_up_x_float`) | 0.896 (+0.054 ± 0.019) | 0.887 (+0.058 ± 0.012) | 0.864 (+0.046 ± 0.012) |
| 4/7/4/5 (`y7_up_beta_5b`) | not run yet | not run yet | not run yet |
| 4/7/4/6 (`y7_up_beta_6b`) | 0.904 (+0.063 ± 0.024) | 0.885 (+0.056 ± 0.035) | 0.852 (+0.035 ± 0.013) |
| 4/7/4/7 (`y7_up_beta_7b`) | not run yet | not run yet | not run yet |
| 4/7/4/float (`y7_up_beta_float`) | 0.888 (+0.046 ± 0.016) | 0.890 (+0.061 ± 0.018) | 0.854 (+0.037 ± 0.014) |
| 4/7/5/4 (`y7_up_alpha_5b`) | not run yet | not run yet | not run yet |
| 4/7/6/4 (`y7_up_alpha_6b`) | 0.893 (+0.051 ± 0.017) | 0.893 (+0.063 ± 0.012) | 0.841 (+0.023 ± 0.018) |
| 4/7/7/4 (`y7_up_alpha_7b`) | not run yet | not run yet | not run yet |
| 4/7/float/4 (`y7_up_alpha_float`) | 0.894 (+0.053 ± 0.017) | 0.886 (+0.056 ± 0.012) | 0.843 (+0.025 ± 0.014) |

## Trials kept per tagger training (kept of launched)

| scenario | AAAA baseline | AAAA candheads | AAAA track | AAAA trackmva | AAAI baseline | AAAI candheads | AAAI track | AAAI trackmva | IAAA baseline | IAAA candheads | IAAA track | IAAA trackmva |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `y7_up_x_6b` | 3 of 10 | - of - | 4 of 10 | 6 of 10 | 3 of 10 | - of - | 3 of 10 | 3 of 20 | 3 of 10 | - of - | 4 of 10 | 3 of 10 |
| `y7_up_x_float` | 3 of 10 | - of - | 4 of 10 | 4 of 10 | 4 of 20 | - of - | 4 of 10 | 4 of 10 | 4 of 10 | - of - | 4 of 10 | 4 of 10 |
| `y7_up_beta_6b` | 3 of 10 | - of - | 4 of 10 | 4 of 10 | 4 of 10 | - of - | 3 of 10 | 3 of 10 | 3 of 10 | - of - | 5 of 10 | 5 of 10 |
| `y7_up_beta_float` | 3 of 10 | - of - | 5 of 10 | 4 of 10 | 3 of 10 | - of - | 4 of 10 | 4 of 10 | 3 of 10 | - of - | 4 of 10 | 5 of 10 |
| `y7_up_alpha_6b` | 3 of 10 | - of - | 4 of 10 | 4 of 10 | 3 of 10 | - of - | 3 of 10 | 3 of 10 | 3 of 10 | - of - | 3 of 10 | 5 of 10 |
| `y7_up_alpha_float` | 3 of 10 | - of - | 5 of 10 | 4 of 10 | 6 of 20 | - of - | 4 of 10 | 4 of 20 | 3 of 10 | - of - | 4 of 10 | 4 of 10 |

Per-jet scores of every trial: `<run folder>/preds/`; run folders `/Volumes/WDMac/smartpixels_scratch/tagger_slimtier_prompt/<scenario>_qheads_enlarged_reencoded/`. Joint classifier test of the parametrization with each scenario's enlarged heads: `~/smartpixels/scratch_local/spixbits/checks/param_closure_p4_qheads_enlarged_*.json`.

