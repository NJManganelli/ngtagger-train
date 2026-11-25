# Tagger input sets on the seven points: what each block of inputs is worth (prompt collection)

Updated 2026-11-19 00:13 (machine clock, CST).

Jet tagger on the slim tagger tier, TTbar (8,500 common events, 1,693 test), prompt track collection. Seven points: the
reference "unquantized, no cluster limit" and six quantization scenarios (bits for x / y / alpha / beta of the SmartPixels
cluster; "network, float" = the network's outputs unquantized). Detector scenarios AAAA, AAAI, IAAA (SmartPixels layers) and,
for the reference, IIII (outer tracker only). Per tagger training: 10 trials + 10 more where fewer than three are kept, best
three averaged; working point = each tagger's own light-jet fake rate. "short" = fewer than three kept trials: not quoted.
SmartPixels angles are placeholders: no design conclusion.

## What each input set contains

| input set | candidates | raw track quantities | six track-quality head outputs | start radius (low, median, high) |
|---|---|---|---|---|
| candidates only (`baseline`) | yes | no | no | no |
| candidates + track-quality heads (`candheads`) | yes | no | yes | no |
| candidates + track MVA outputs (`candmva`) | yes | no | yes | yes, reduced form |
| + track quantities (`track`) | yes | yes | no | no |
| + track quantities and track-quality heads (`trackmva`) | yes | yes | yes | no |
| + track quantities, heads and start radius (`trackstart`) | yes | yes | yes | yes, full form |

Candidates: the 16 PUPPI candidates of the jet as the tagger has them today. Raw track quantities: the constituent track's
parameters, fit quality, resolution and inner-tracker hits. Track-quality head outputs: the six per-track heads, retrained on
each point's own tracks. Start radius: the start-radius head's 16 / 50 / 84 % read-out of ln r. Reduced form = without
per-surface inputs, trained out of fold on each point's own tracks (the only form a quantization scenario can be given); full
form = the step-2 head with per-surface inputs, which exists for the reference only, so the last input set is quoted there only.

## b efficiency at the 10 % light-jet fake rate: values

Value ± event-bootstrap error of the value.

### AAAA

| point | candidates only | candidates + track-quality heads | candidates + track MVA outputs | + track quantities | + track quantities and track-quality heads | + track quantities, heads and start radius |
|---|---|---|---|---|---|---|
| unquantized, no cluster limit | 0.714 ± 0.013 | 0.736 ± 0.010 | 0.804 ± 0.008 | 0.772 ± 0.010 | 0.763 ± 0.010 | 0.805 ± 0.010 |
| 4/7/4/4 | 0.694 ± 0.012 | 0.738 ± 0.011 | 0.782 ± 0.011 | 0.765 ± 0.011 | 0.755 ± 0.011 | reference only |
| 4/4/4/4 | 0.553 ± 0.014 | 0.617 ± 0.012 | 0.665 ± 0.010 | 0.620 ± 0.014 | 0.635 ± 0.012 | reference only |
| network, float | 0.705 ± 0.012 | 0.746 ± 0.010 | 0.797 ± 0.011 | 0.777 ± 0.010 | 0.758 ± 0.009 | reference only |
| 6/7/4/4 | 0.685 ± 0.012 | 0.715 ± 0.013 | 0.770 ± 0.010 | 0.746 ± 0.011 | 0.755 ± 0.011 | reference only |
| 4/7/4/6 | 0.693 ± 0.012 | 0.716 ± 0.012 | 0.790 ± 0.009 | 0.768 ± 0.011 | 0.749 ± 0.011 | reference only |
| 4/7/6/4 | 0.679 ± 0.012 | 0.722 ± 0.012 | 0.773 ± 0.010 | 0.743 ± 0.010 | 0.741 ± 0.011 | reference only |

### AAAI

| point | candidates only | candidates + track-quality heads | candidates + track MVA outputs | + track quantities | + track quantities and track-quality heads | + track quantities, heads and start radius |
|---|---|---|---|---|---|---|
| unquantized, no cluster limit | 0.703 ± 0.010 | 0.756 ± 0.009 | 0.797 ± 0.009 | 0.779 ± 0.009 | 0.776 ± 0.009 | 0.802 ± 0.010 |
| 4/7/4/4 | 0.676 ± 0.013 | 0.727 ± 0.011 | 0.774 ± 0.009 | 0.721 ± 0.011 | 0.751 ± 0.009 | reference only |
| 4/4/4/4 | 0.541 ± 0.015 | 0.615 ± 0.013 | 0.666 ± 0.011 | 0.592 ± 0.015 | 0.642 ± 0.012 | reference only |
| network, float | 0.707 ± 0.011 | 0.745 ± 0.011 | 0.800 ± 0.010 | 0.751 ± 0.012 | 0.754 ± 0.011 | reference only |
| 6/7/4/4 | 0.703 ± 0.012 | 0.723 ± 0.011 | 0.773 ± 0.010 | 0.740 ± 0.011 | 0.764 ± 0.011 | reference only |
| 4/7/4/6 | 0.698 ± 0.012 | 0.706 ± 0.011 | 0.784 ± 0.010 | 0.722 ± 0.011 | 0.752 ± 0.012 | reference only |
| 4/7/6/4 | 0.668 ± 0.013 | 0.714 ± 0.011 | 0.770 ± 0.011 | 0.746 ± 0.010 | 0.760 ± 0.009 | reference only |

### IAAA

| point | candidates only | candidates + track-quality heads | candidates + track MVA outputs | + track quantities | + track quantities and track-quality heads | + track quantities, heads and start radius |
|---|---|---|---|---|---|---|
| unquantized, no cluster limit | 0.607 ± 0.012 | 0.631 ± 0.012 | 0.706 ± 0.010 | 0.674 ± 0.011 | 0.675 ± 0.012 | 0.712 ± 0.009 |
| 4/7/4/4 | 0.585 ± 0.016 | 0.632 ± 0.012 | 0.679 ± 0.011 | 0.653 ± 0.013 | 0.653 ± 0.011 | reference only |
| 4/4/4/4 | 0.465 ± 0.013 | 0.536 ± 0.011 | 0.582 ± 0.012 | 0.577 ± 0.015 | 0.586 ± 0.014 | reference only |
| network, float | 0.612 ± 0.014 | 0.666 ± 0.010 | 0.696 ± 0.010 | 0.681 ± 0.014 | 0.695 ± 0.013 | reference only |
| 6/7/4/4 | 0.572 ± 0.015 | 0.638 ± 0.012 | 0.679 ± 0.010 | 0.646 ± 0.013 | 0.665 ± 0.012 | reference only |
| 4/7/4/6 | 0.587 ± 0.014 | 0.618 ± 0.013 | 0.681 ± 0.012 | 0.656 ± 0.014 | 0.646 ± 0.013 | reference only |
| 4/7/6/4 | 0.583 ± 0.016 | 0.632 ± 0.013 | 0.668 ± 0.011 | 0.623 ± 0.014 | 0.660 ± 0.010 | reference only |

### IIII (outer tracker only; reference)

| point | candidates only | candidates + track-quality heads | candidates + track MVA outputs | + track quantities | + track quantities and track-quality heads | + track quantities, heads and start radius |
|---|---|---|---|---|---|---|
| unquantized, no cluster limit | 0.331 ± 0.016 | 0.324 ± 0.015 | 0.331 ± 0.017 | 0.293 ± 0.014 | 0.295 ± 0.015 | 0.316 ± 0.015 |

## b efficiency at the 10 % light-jet fake rate: paired differences that isolate each block

Difference between two input sets of the same point and detector scenario, on the same test events with the same bootstrap
replicates; error = paired event bootstrap ⊕ trial spread of both.

### start-radius head (reduced form): "candidates + track MVA outputs" minus "candidates + track-quality heads"

| point | AAAA | AAAI | IAAA |
|---|---|---|---|
| unquantized, no cluster limit | +0.068 ± 0.012 | +0.041 ± 0.014 | +0.075 ± 0.020 |
| 4/7/4/4 | +0.044 ± 0.014 | +0.047 ± 0.010 | +0.048 ± 0.015 |
| 4/4/4/4 | +0.049 ± 0.014 | +0.052 ± 0.017 | +0.046 ± 0.053 |
| network, float | +0.051 ± 0.017 | +0.054 ± 0.017 | +0.030 ± 0.017 |
| 6/7/4/4 | +0.055 ± 0.015 | +0.050 ± 0.012 | +0.040 ± 0.023 |
| 4/7/4/6 | +0.074 ± 0.015 | +0.079 ± 0.015 | +0.063 ± 0.024 |
| 4/7/6/4 | +0.051 ± 0.012 | +0.056 ± 0.019 | +0.036 ± 0.026 |

### track-quality heads alone: "candidates + track-quality heads" minus "candidates only"

| point | AAAA | AAAI | IAAA |
|---|---|---|---|
| unquantized, no cluster limit | +0.022 ± 0.012 | +0.053 ± 0.014 | +0.023 ± 0.021 |
| 4/7/4/4 | +0.044 ± 0.017 | +0.051 ± 0.016 | +0.046 ± 0.017 |
| 4/4/4/4 | +0.063 ± 0.036 | +0.074 ± 0.023 | +0.072 ± 0.054 |
| network, float | +0.041 ± 0.025 | +0.038 ± 0.020 | +0.054 ± 0.016 |
| 6/7/4/4 | +0.030 ± 0.018 | +0.020 ± 0.015 | +0.066 ± 0.023 |
| 4/7/4/6 | +0.023 ± 0.021 | +0.008 ± 0.016 | +0.031 ± 0.026 |
| 4/7/6/4 | +0.043 ± 0.014 | +0.047 ± 0.034 | +0.049 ± 0.029 |

### raw track quantities: "+ track quantities and track-quality heads" minus "candidates + track-quality heads"

| point | AAAA | AAAI | IAAA |
|---|---|---|---|
| unquantized, no cluster limit | +0.027 ± 0.012 | +0.020 ± 0.012 | +0.044 ± 0.023 |
| 4/7/4/4 | +0.017 ± 0.014 | +0.024 ± 0.009 | +0.021 ± 0.029 |
| 4/4/4/4 | +0.018 ± 0.020 | +0.028 ± 0.021 | +0.050 ± 0.067 |
| network, float | +0.012 ± 0.020 | +0.009 ± 0.019 | +0.028 ± 0.016 |
| 6/7/4/4 | +0.040 ± 0.017 | +0.042 ± 0.016 | +0.026 ± 0.023 |
| 4/7/4/6 | +0.032 ± 0.018 | +0.046 ± 0.016 | +0.027 ± 0.026 |
| 4/7/6/4 | +0.020 ± 0.015 | +0.046 ± 0.017 | +0.028 ± 0.025 |

### everything together against candidates + track MVA outputs: "+ track quantities, heads and start radius" minus "candidates + track MVA outputs"

| point | AAAA | AAAI | IAAA |
|---|---|---|---|
| unquantized, no cluster limit | +0.000 ± 0.009 | +0.005 ± 0.011 | +0.006 ± 0.010 |

### Outer tracker only (IIII), reference

| difference | IIII |
|---|---|
| start-radius head (reduced form), outer tracker only: "candidates + track MVA outputs" minus "candidates + track-quality heads" | +0.007 ± 0.024 |
| track-quality heads alone, outer tracker only: "candidates + track-quality heads" minus "candidates only" | -0.007 ± 0.015 |

## b efficiency at the 10 % light-jet fake rate: each quantization scenario against the reference and against 4/7/4/4, "candidates + track MVA outputs"

The same input set at two points, on the same test events with the same bootstrap replicates; error as above.

### minus unquantized, no cluster limit

| point | AAAA | AAAI | IAAA |
|---|---|---|---|
| 4/7/4/4 | -0.023 ± 0.013 | -0.023 ± 0.011 | -0.027 ± 0.010 |
| 4/4/4/4 | -0.139 ± 0.013 | -0.131 ± 0.014 | -0.124 ± 0.017 |
| network, float | -0.008 ± 0.011 | +0.002 ± 0.013 | -0.010 ± 0.012 |
| 6/7/4/4 | -0.034 ± 0.011 | -0.024 ± 0.012 | -0.027 ± 0.013 |
| 4/7/4/6 | -0.015 ± 0.013 | -0.013 ± 0.010 | -0.025 ± 0.012 |
| 4/7/6/4 | -0.032 ± 0.012 | -0.027 ± 0.014 | -0.038 ± 0.014 |

### minus 4/7/4/4

| point | AAAA | AAAI | IAAA |
|---|---|---|---|
| 4/4/4/4 | -0.116 ± 0.013 | -0.108 ± 0.013 | -0.098 ± 0.017 |
| network, float | +0.015 ± 0.011 | +0.025 ± 0.011 | +0.016 ± 0.012 |
| 6/7/4/4 | -0.012 ± 0.010 | -0.001 ± 0.011 | -0.001 ± 0.013 |
| 4/7/4/6 | +0.008 ± 0.013 | +0.010 ± 0.008 | +0.002 ± 0.011 |
| 4/7/6/4 | -0.009 ± 0.011 | -0.004 ± 0.012 | -0.011 ± 0.014 |

## b efficiency at the 1 % light-jet fake rate: values

Value ± event-bootstrap error of the value.

### AAAA

| point | candidates only | candidates + track-quality heads | candidates + track MVA outputs | + track quantities | + track quantities and track-quality heads | + track quantities, heads and start radius |
|---|---|---|---|---|---|---|
| unquantized, no cluster limit | 0.417 ± 0.025 | 0.420 ± 0.020 | 0.539 ± 0.014 | 0.487 ± 0.030 | 0.437 ± 0.018 | 0.535 ± 0.025 |
| 4/7/4/4 | 0.350 ± 0.026 | 0.449 ± 0.024 | 0.521 ± 0.016 | 0.508 ± 0.022 | 0.460 ± 0.031 | reference only |
| 4/4/4/4 | 0.203 ± 0.020 | 0.297 ± 0.015 | 0.379 ± 0.021 | 0.282 ± 0.023 | 0.350 ± 0.021 | reference only |
| network, float | 0.359 ± 0.025 | 0.468 ± 0.032 | 0.534 ± 0.027 | 0.498 ± 0.029 | 0.485 ± 0.026 | reference only |
| 6/7/4/4 | 0.346 ± 0.026 | 0.426 ± 0.024 | 0.510 ± 0.023 | 0.468 ± 0.022 | 0.494 ± 0.016 | reference only |
| 4/7/4/6 | 0.362 ± 0.031 | 0.423 ± 0.031 | 0.551 ± 0.019 | 0.490 ± 0.022 | 0.446 ± 0.017 | reference only |
| 4/7/6/4 | 0.333 ± 0.028 | 0.407 ± 0.022 | 0.480 ± 0.032 | 0.511 ± 0.020 | 0.472 ± 0.021 | reference only |

### AAAI

| point | candidates only | candidates + track-quality heads | candidates + track MVA outputs | + track quantities | + track quantities and track-quality heads | + track quantities, heads and start radius |
|---|---|---|---|---|---|---|
| unquantized, no cluster limit | 0.399 ± 0.015 | 0.474 ± 0.033 | 0.544 ± 0.018 | 0.519 ± 0.025 | 0.502 ± 0.028 | 0.533 ± 0.026 |
| 4/7/4/4 | 0.352 ± 0.027 | 0.388 ± 0.017 | 0.505 ± 0.025 | 0.427 ± 0.021 | 0.463 ± 0.019 | reference only |
| 4/4/4/4 | 0.186 ± 0.015 | 0.305 ± 0.017 | 0.400 ± 0.033 | 0.272 ± 0.014 | 0.322 ± 0.031 | reference only |
| network, float | 0.370 ± 0.020 | 0.459 ± 0.026 | 0.549 ± 0.021 | 0.446 ± 0.028 | 0.474 ± 0.025 | reference only |
| 6/7/4/4 | 0.378 ± 0.016 | 0.434 ± 0.015 | 0.536 ± 0.022 | 0.440 ± 0.025 | 0.466 ± 0.025 | reference only |
| 4/7/4/6 | 0.371 ± 0.023 | 0.435 ± 0.023 | 0.549 ± 0.024 | 0.416 ± 0.032 | 0.469 ± 0.016 | reference only |
| 4/7/6/4 | 0.351 ± 0.029 | 0.418 ± 0.031 | 0.520 ± 0.029 | 0.460 ± 0.027 | 0.495 ± 0.019 | reference only |

### IAAA

| point | candidates only | candidates + track-quality heads | candidates + track MVA outputs | + track quantities | + track quantities and track-quality heads | + track quantities, heads and start radius |
|---|---|---|---|---|---|---|
| unquantized, no cluster limit | 0.274 ± 0.019 | 0.334 ± 0.025 | 0.451 ± 0.026 | 0.385 ± 0.021 | 0.377 ± 0.023 | 0.455 ± 0.020 |
| 4/7/4/4 | 0.267 ± 0.028 | 0.303 ± 0.022 | 0.429 ± 0.026 | 0.335 ± 0.022 | 0.330 ± 0.019 | reference only |
| 4/4/4/4 | 0.151 ± 0.018 | 0.250 ± 0.018 | 0.298 ± 0.015 | 0.286 ± 0.016 | 0.288 ± 0.018 | reference only |
| network, float | 0.270 ± 0.025 | 0.375 ± 0.020 | 0.418 ± 0.020 | 0.377 ± 0.019 | 0.428 ± 0.022 | reference only |
| 6/7/4/4 | 0.230 ± 0.024 | 0.317 ± 0.023 | 0.394 ± 0.026 | 0.346 ± 0.019 | 0.381 ± 0.022 | reference only |
| 4/7/4/6 | 0.268 ± 0.018 | 0.316 ± 0.027 | 0.408 ± 0.020 | 0.385 ± 0.016 | 0.351 ± 0.022 | reference only |
| 4/7/6/4 | 0.251 ± 0.028 | 0.321 ± 0.024 | 0.388 ± 0.023 | 0.300 ± 0.025 | 0.364 ± 0.021 | reference only |

### IIII (outer tracker only; reference)

| point | candidates only | candidates + track-quality heads | candidates + track MVA outputs | + track quantities | + track quantities and track-quality heads | + track quantities, heads and start radius |
|---|---|---|---|---|---|---|
| unquantized, no cluster limit | 0.098 ± 0.009 | 0.098 ± 0.009 | 0.079 ± 0.006 | 0.079 ± 0.007 | 0.087 ± 0.007 | 0.087 ± 0.007 |

## b efficiency at the 1 % light-jet fake rate: paired differences that isolate each block

Difference between two input sets of the same point and detector scenario, on the same test events with the same bootstrap
replicates; error = paired event bootstrap ⊕ trial spread of both.

### start-radius head (reduced form): "candidates + track MVA outputs" minus "candidates + track-quality heads"

| point | AAAA | AAAI | IAAA |
|---|---|---|---|
| unquantized, no cluster limit | +0.119 ± 0.026 | +0.070 ± 0.035 | +0.117 ± 0.048 |
| 4/7/4/4 | +0.072 ± 0.027 | +0.117 ± 0.056 | +0.126 ± 0.036 |
| 4/4/4/4 | +0.083 ± 0.024 | +0.096 ± 0.034 | +0.048 ± 0.050 |
| network, float | +0.067 ± 0.038 | +0.089 ± 0.041 | +0.043 ± 0.027 |
| 6/7/4/4 | +0.084 ± 0.030 | +0.102 ± 0.029 | +0.078 ± 0.040 |
| 4/7/4/6 | +0.128 ± 0.035 | +0.114 ± 0.032 | +0.092 ± 0.037 |
| 4/7/6/4 | +0.074 ± 0.031 | +0.102 ± 0.052 | +0.068 ± 0.040 |

### track-quality heads alone: "candidates + track-quality heads" minus "candidates only"

| point | AAAA | AAAI | IAAA |
|---|---|---|---|
| unquantized, no cluster limit | +0.003 ± 0.037 | +0.075 ± 0.034 | +0.059 ± 0.042 |
| 4/7/4/4 | +0.099 ± 0.035 | +0.036 ± 0.042 | +0.036 ± 0.037 |
| 4/4/4/4 | +0.094 ± 0.055 | +0.118 ± 0.043 | +0.099 ± 0.059 |
| network, float | +0.108 ± 0.040 | +0.089 ± 0.044 | +0.105 ± 0.033 |
| 6/7/4/4 | +0.080 ± 0.041 | +0.056 ± 0.021 | +0.087 ± 0.041 |
| 4/7/4/6 | +0.060 ± 0.045 | +0.064 ± 0.032 | +0.048 ± 0.042 |
| 4/7/6/4 | +0.074 ± 0.033 | +0.067 ± 0.076 | +0.069 ± 0.049 |

### raw track quantities: "+ track quantities and track-quality heads" minus "candidates + track-quality heads"

| point | AAAA | AAAI | IAAA |
|---|---|---|---|
| unquantized, no cluster limit | +0.016 ± 0.035 | +0.027 ± 0.037 | +0.044 ± 0.042 |
| 4/7/4/4 | +0.011 ± 0.033 | +0.075 ± 0.035 | +0.027 ± 0.043 |
| 4/4/4/4 | +0.053 ± 0.039 | +0.018 ± 0.033 | +0.038 ± 0.070 |
| network, float | +0.017 ± 0.038 | +0.014 ± 0.045 | +0.053 ± 0.027 |
| 6/7/4/4 | +0.068 ± 0.067 | +0.032 ± 0.031 | +0.064 ± 0.046 |
| 4/7/4/6 | +0.023 ± 0.067 | +0.034 ± 0.028 | +0.035 ± 0.041 |
| 4/7/6/4 | +0.065 ± 0.043 | +0.077 ± 0.060 | +0.043 ± 0.038 |

### everything together against candidates + track MVA outputs: "+ track quantities, heads and start radius" minus "candidates + track MVA outputs"

| point | AAAA | AAAI | IAAA |
|---|---|---|---|
| unquantized, no cluster limit | -0.004 ± 0.028 | -0.011 ± 0.036 | +0.004 ± 0.038 |

### Outer tracker only (IIII), reference

| difference | IIII |
|---|---|
| start-radius head (reduced form), outer tracker only: "candidates + track MVA outputs" minus "candidates + track-quality heads" | -0.019 ± 0.010 |
| track-quality heads alone, outer tracker only: "candidates + track-quality heads" minus "candidates only" | -0.000 ± 0.013 |

## b efficiency at the 1 % light-jet fake rate: each quantization scenario against the reference and against 4/7/4/4, "candidates + track MVA outputs"

The same input set at two points, on the same test events with the same bootstrap replicates; error as above.

### minus unquantized, no cluster limit

| point | AAAA | AAAI | IAAA |
|---|---|---|---|
| 4/7/4/4 | -0.018 ± 0.020 | -0.039 ± 0.052 | -0.021 ± 0.043 |
| 4/4/4/4 | -0.160 ± 0.024 | -0.144 ± 0.038 | -0.153 ± 0.039 |
| network, float | -0.005 ± 0.028 | +0.005 ± 0.026 | -0.032 ± 0.036 |
| 6/7/4/4 | -0.029 ± 0.023 | -0.008 ± 0.031 | -0.056 ± 0.040 |
| 4/7/4/6 | +0.012 ± 0.028 | +0.005 ± 0.031 | -0.042 ± 0.041 |
| 4/7/6/4 | -0.059 ± 0.035 | -0.024 ± 0.033 | -0.062 ± 0.043 |

### minus 4/7/4/4

| point | AAAA | AAAI | IAAA |
|---|---|---|---|
| 4/4/4/4 | -0.142 ± 0.025 | -0.105 ± 0.058 | -0.131 ± 0.031 |
| network, float | +0.014 ± 0.028 | +0.044 ± 0.054 | -0.011 ± 0.028 |
| 6/7/4/4 | -0.011 ± 0.025 | +0.031 ± 0.055 | -0.035 ± 0.032 |
| 4/7/4/6 | +0.030 ± 0.029 | +0.044 ± 0.055 | -0.021 ± 0.033 |
| 4/7/6/4 | -0.041 ± 0.034 | +0.015 ± 0.056 | -0.041 ± 0.034 |

## b-against-light AUC: values

Value ± event-bootstrap error of the value.

### AAAA

| point | candidates only | candidates + track-quality heads | candidates + track MVA outputs | + track quantities | + track quantities and track-quality heads | + track quantities, heads and start radius |
|---|---|---|---|---|---|---|
| unquantized, no cluster limit | 0.885 ± 0.004 | 0.885 ± 0.004 | 0.920 ± 0.003 | 0.906 ± 0.004 | 0.895 ± 0.004 | 0.922 ± 0.003 |
| 4/7/4/4 | 0.881 ± 0.004 | 0.891 ± 0.004 | 0.912 ± 0.004 | 0.901 ± 0.004 | 0.898 ± 0.004 | reference only |
| 4/4/4/4 | 0.823 ± 0.005 | 0.839 ± 0.005 | 0.855 ± 0.005 | 0.842 ± 0.005 | 0.842 ± 0.005 | reference only |
| network, float | 0.881 ± 0.004 | 0.897 ± 0.004 | 0.917 ± 0.003 | 0.902 ± 0.004 | 0.900 ± 0.004 | reference only |
| 6/7/4/4 | 0.875 ± 0.004 | 0.887 ± 0.004 | 0.910 ± 0.004 | 0.892 ± 0.004 | 0.897 ± 0.004 | reference only |
| 4/7/4/6 | 0.875 ± 0.004 | 0.887 ± 0.004 | 0.914 ± 0.003 | 0.904 ± 0.004 | 0.896 ± 0.004 | reference only |
| 4/7/6/4 | 0.872 ± 0.005 | 0.886 ± 0.004 | 0.908 ± 0.004 | 0.893 ± 0.004 | 0.892 ± 0.004 | reference only |

### AAAI

| point | candidates only | candidates + track-quality heads | candidates + track MVA outputs | + track quantities | + track quantities and track-quality heads | + track quantities, heads and start radius |
|---|---|---|---|---|---|---|
| unquantized, no cluster limit | 0.884 ± 0.004 | 0.895 ± 0.004 | 0.919 ± 0.003 | 0.907 ± 0.004 | 0.904 ± 0.004 | 0.919 ± 0.003 |
| 4/7/4/4 | 0.872 ± 0.005 | 0.886 ± 0.004 | 0.906 ± 0.004 | 0.889 ± 0.004 | 0.894 ± 0.004 | reference only |
| 4/4/4/4 | 0.820 ± 0.005 | 0.845 ± 0.005 | 0.858 ± 0.005 | 0.829 ± 0.005 | 0.847 ± 0.005 | reference only |
| network, float | 0.881 ± 0.004 | 0.889 ± 0.004 | 0.917 ± 0.003 | 0.891 ± 0.004 | 0.895 ± 0.004 | reference only |
| 6/7/4/4 | 0.879 ± 0.004 | 0.887 ± 0.004 | 0.909 ± 0.004 | 0.890 ± 0.004 | 0.897 ± 0.004 | reference only |
| 4/7/4/6 | 0.875 ± 0.004 | 0.878 ± 0.004 | 0.911 ± 0.004 | 0.885 ± 0.004 | 0.893 ± 0.004 | reference only |
| 4/7/6/4 | 0.867 ± 0.005 | 0.883 ± 0.004 | 0.907 ± 0.004 | 0.893 ± 0.004 | 0.899 ± 0.004 | reference only |

### IAAA

| point | candidates only | candidates + track-quality heads | candidates + track MVA outputs | + track quantities | + track quantities and track-quality heads | + track quantities, heads and start radius |
|---|---|---|---|---|---|---|
| unquantized, no cluster limit | 0.842 ± 0.005 | 0.849 ± 0.005 | 0.874 ± 0.004 | 0.862 ± 0.005 | 0.857 ± 0.005 | 0.877 ± 0.005 |
| 4/7/4/4 | 0.832 ± 0.005 | 0.848 ± 0.005 | 0.865 ± 0.005 | 0.850 ± 0.005 | 0.857 ± 0.005 | reference only |
| 4/4/4/4 | 0.781 ± 0.006 | 0.812 ± 0.006 | 0.823 ± 0.006 | 0.818 ± 0.006 | 0.826 ± 0.005 | reference only |
| network, float | 0.842 ± 0.005 | 0.853 ± 0.005 | 0.875 ± 0.004 | 0.861 ± 0.005 | 0.872 ± 0.004 | reference only |
| 6/7/4/4 | 0.828 ± 0.005 | 0.845 ± 0.005 | 0.868 ± 0.005 | 0.846 ± 0.005 | 0.857 ± 0.005 | reference only |
| 4/7/4/6 | 0.833 ± 0.005 | 0.849 ± 0.005 | 0.869 ± 0.004 | 0.852 ± 0.005 | 0.853 ± 0.005 | reference only |
| 4/7/6/4 | 0.830 ± 0.005 | 0.838 ± 0.005 | 0.863 ± 0.005 | 0.841 ± 0.005 | 0.864 ± 0.005 | reference only |

### IIII (outer tracker only; reference)

| point | candidates only | candidates + track-quality heads | candidates + track MVA outputs | + track quantities | + track quantities and track-quality heads | + track quantities, heads and start radius |
|---|---|---|---|---|---|---|
| unquantized, no cluster limit | 0.707 ± 0.007 | 0.690 ± 0.007 | 0.700 ± 0.007 | 0.674 ± 0.007 | 0.678 ± 0.007 | 0.698 ± 0.007 |

## b-against-light AUC: paired differences that isolate each block

Difference between two input sets of the same point and detector scenario, on the same test events with the same bootstrap
replicates; error = paired event bootstrap ⊕ trial spread of both.

### start-radius head (reduced form): "candidates + track MVA outputs" minus "candidates + track-quality heads"

| point | AAAA | AAAI | IAAA |
|---|---|---|---|
| unquantized, no cluster limit | +0.035 ± 0.004 | +0.024 ± 0.005 | +0.025 ± 0.007 |
| 4/7/4/4 | +0.021 ± 0.006 | +0.021 ± 0.004 | +0.016 ± 0.006 |
| 4/4/4/4 | +0.016 ± 0.005 | +0.013 ± 0.008 | +0.012 ± 0.025 |
| network, float | +0.020 ± 0.010 | +0.029 ± 0.009 | +0.022 ± 0.011 |
| 6/7/4/4 | +0.022 ± 0.003 | +0.022 ± 0.004 | +0.023 ± 0.011 |
| 4/7/4/6 | +0.028 ± 0.007 | +0.033 ± 0.006 | +0.020 ± 0.007 |
| 4/7/6/4 | +0.022 ± 0.007 | +0.024 ± 0.008 | +0.025 ± 0.008 |

### track-quality heads alone: "candidates + track-quality heads" minus "candidates only"

| point | AAAA | AAAI | IAAA |
|---|---|---|---|
| unquantized, no cluster limit | -0.001 ± 0.006 | +0.011 ± 0.005 | +0.007 ± 0.006 |
| 4/7/4/4 | +0.011 ± 0.008 | +0.014 ± 0.004 | +0.016 ± 0.006 |
| 4/4/4/4 | +0.017 ± 0.013 | +0.025 ± 0.010 | +0.031 ± 0.026 |
| network, float | +0.016 ± 0.013 | +0.008 ± 0.010 | +0.012 ± 0.005 |
| 6/7/4/4 | +0.012 ± 0.005 | +0.008 ± 0.005 | +0.017 ± 0.008 |
| 4/7/4/6 | +0.012 ± 0.008 | +0.003 ± 0.006 | +0.016 ± 0.005 |
| 4/7/6/4 | +0.014 ± 0.007 | +0.015 ± 0.008 | +0.008 ± 0.005 |

### raw track quantities: "+ track quantities and track-quality heads" minus "candidates + track-quality heads"

| point | AAAA | AAAI | IAAA |
|---|---|---|---|
| unquantized, no cluster limit | +0.010 ± 0.003 | +0.009 ± 0.004 | +0.008 ± 0.007 |
| 4/7/4/4 | +0.007 ± 0.007 | +0.008 ± 0.005 | +0.009 ± 0.010 |
| 4/4/4/4 | +0.003 ± 0.008 | +0.002 ± 0.009 | +0.014 ± 0.032 |
| network, float | +0.003 ± 0.011 | +0.006 ± 0.009 | +0.019 ± 0.005 |
| 6/7/4/4 | +0.010 ± 0.004 | +0.010 ± 0.006 | +0.012 ± 0.010 |
| 4/7/4/6 | +0.009 ± 0.006 | +0.016 ± 0.006 | +0.004 ± 0.004 |
| 4/7/6/4 | +0.006 ± 0.006 | +0.017 ± 0.008 | +0.026 ± 0.008 |

### everything together against candidates + track MVA outputs: "+ track quantities, heads and start radius" minus "candidates + track MVA outputs"

| point | AAAA | AAAI | IAAA |
|---|---|---|---|
| unquantized, no cluster limit | +0.002 ± 0.004 | +0.000 ± 0.004 | +0.003 ± 0.005 |

### Outer tracker only (IIII), reference

| difference | IIII |
|---|---|
| start-radius head (reduced form), outer tracker only: "candidates + track MVA outputs" minus "candidates + track-quality heads" | +0.010 ± 0.013 |
| track-quality heads alone, outer tracker only: "candidates + track-quality heads" minus "candidates only" | -0.017 ± 0.007 |

## b-against-light AUC: each quantization scenario against the reference and against 4/7/4/4, "candidates + track MVA outputs"

The same input set at two points, on the same test events with the same bootstrap replicates; error as above.

### minus unquantized, no cluster limit

| point | AAAA | AAAI | IAAA |
|---|---|---|---|
| 4/7/4/4 | -0.008 ± 0.004 | -0.012 ± 0.004 | -0.009 ± 0.005 |
| 4/4/4/4 | -0.065 ± 0.005 | -0.061 ± 0.005 | -0.050 ± 0.006 |
| network, float | -0.003 ± 0.004 | -0.002 ± 0.005 | +0.002 ± 0.010 |
| 6/7/4/4 | -0.010 ± 0.003 | -0.010 ± 0.004 | -0.005 ± 0.008 |
| 4/7/4/6 | -0.005 ± 0.007 | -0.008 ± 0.004 | -0.004 ± 0.007 |
| 4/7/6/4 | -0.012 ± 0.005 | -0.012 ± 0.006 | -0.011 ± 0.008 |

### minus 4/7/4/4

| point | AAAA | AAAI | IAAA |
|---|---|---|---|
| 4/4/4/4 | -0.057 ± 0.005 | -0.049 ± 0.004 | -0.041 ± 0.005 |
| network, float | +0.005 ± 0.004 | +0.011 ± 0.004 | +0.011 ± 0.010 |
| 6/7/4/4 | -0.002 ± 0.004 | +0.003 ± 0.003 | +0.003 ± 0.008 |
| 4/7/4/6 | +0.003 ± 0.007 | +0.004 ± 0.003 | +0.004 ± 0.007 |
| 4/7/6/4 | -0.004 ± 0.005 | +0.000 ± 0.005 | -0.002 ± 0.008 |

## Trials kept per tagger training (kept of launched)

| point | detector scenario | candidates only | candidates + track-quality heads | candidates + track MVA outputs | + track quantities | + track quantities and track-quality heads | + track quantities, heads and start radius |
|---|---|---|---|---|---|---|---|
| unquantized, no cluster limit | AAAA | 6 of 10 | 3 of 10 | 3 of 10 | 4 of 10 | 4 of 10 | 4 of 20 |
| unquantized, no cluster limit | AAAI | 3 of 10 | 3 of 10 | 4 of 20 | 5 of 20 | 3 of 10 | 5 of 10 |
| unquantized, no cluster limit | IAAA | 4 of 10 | 3 of 10 | 3 of 10 | 3 of 10 | 4 of 10 | 4 of 10 |
| unquantized, no cluster limit | IIII | 5 of 20 | 3 of 10 | 5 of 20 | 5 of 10 | 4 of 20 | 3 of 10 |
| 4/7/4/4 | AAAA | 7 of 20 | 5 of 10 | 5 of 20 | 4 of 10 | 4 of 10 | reference only |
| 4/7/4/4 | AAAI | 4 of 10 | 4 of 10 | 3 of 10 | 6 of 20 | 3 of 10 | reference only |
| 4/7/4/4 | IAAA | 4 of 10 | 7 of 20 | 4 of 10 | 3 of 10 | 5 of 10 | reference only |
| 4/4/4/4 | AAAA | 4 of 10 | 6 of 10 | 5 of 20 | 5 of 10 | 5 of 10 | reference only |
| 4/4/4/4 | AAAI | 4 of 20 | 3 of 10 | 6 of 20 | 4 of 10 | 3 of 10 | reference only |
| 4/4/4/4 | IAAA | 4 of 20 | 9 of 20 | 3 of 10 | 7 of 20 | 4 of 10 | reference only |
| network, float | AAAA | 4 of 10 | 8 of 20 | 4 of 20 | 3 of 10 | 4 of 10 | reference only |
| network, float | AAAI | 3 of 10 | 4 of 10 | 5 of 20 | 4 of 10 | 3 of 10 | reference only |
| network, float | IAAA | 3 of 10 | 3 of 10 | 3 of 10 | 3 of 10 | 3 of 10 | reference only |
| 6/7/4/4 | AAAA | 3 of 10 | 5 of 10 | 4 of 10 | 4 of 10 | 6 of 10 | reference only |
| 6/7/4/4 | AAAI | 3 of 10 | 6 of 20 | 3 of 10 | 3 of 10 | 3 of 20 | reference only |
| 6/7/4/4 | IAAA | 3 of 10 | 4 of 10 | 6 of 20 | 4 of 10 | 3 of 10 | reference only |
| 4/7/4/6 | AAAA | 3 of 10 | 6 of 10 | 8 of 20 | 4 of 10 | 4 of 10 | reference only |
| 4/7/4/6 | AAAI | 4 of 10 | 4 of 10 | 5 of 20 | 3 of 10 | 3 of 10 | reference only |
| 4/7/4/6 | IAAA | 3 of 10 | 3 of 10 | 6 of 20 | 5 of 10 | 5 of 10 | reference only |
| 4/7/6/4 | AAAA | 3 of 10 | 3 of 10 | 5 of 10 | 4 of 10 | 4 of 10 | reference only |
| 4/7/6/4 | AAAI | 3 of 10 | 4 of 10 | 3 of 10 | 3 of 10 | 3 of 10 | reference only |
| 4/7/6/4 | IAAA | 3 of 10 | 3 of 10 | 3 of 10 | 3 of 10 | 5 of 10 | reference only |

Run folders: `/Volumes/WDMac/smartpixels_scratch/tagger_slimtier_prompt/<run>/` (per-jet scores of every trial in `preds/`), with <run> = `implemented_now_refheads_enlarged` (unquantized, no cluster limit), `up_y_7b_qheads_enlarged_reencoded` (4/7/4/4), `alloc_4444_qheads_enlarged_reencoded` (4/4/4/4), `network_float_qheads_enlarged_reencoded` (network, float), `y7_up_x_6b_qheads_enlarged_reencoded` (6/7/4/4), `y7_up_beta_6b_qheads_enlarged_reencoded` (4/7/4/6), `y7_up_alpha_6b_qheads_enlarged_reencoded` (4/7/6/4).

## Reading (b efficiency at the 10 % light-jet fake rate)

- Start-radius head (reduced form), added to candidates + track-quality heads: positive at every point and detector
  scenario, +0.03 to +0.08 (errors 0.010 to 0.026; one entry, 4/4/4/4 IAAA, has an error of 0.053 from the trial spread).
  With the outer tracker only (IIII, reference) it is +0.007 ± 0.024: nothing there.
- Track-quality heads alone, added to the candidates: +0.01 to +0.07 with errors of 0.012 to 0.054; clearly positive at some
  points (4/7/4/4: +0.044 to +0.051, errors 0.016 to 0.017) and within one to two errors of zero at others (4/7/4/6: +0.008
  to +0.031, errors 0.016 to 0.026). With the outer tracker only: -0.007 ± 0.015.
- Raw track quantities, added to candidates + track-quality heads: +0.01 to +0.05, errors 0.009 to 0.067; mostly one to two
  and a half errors from zero.
- Everything together against "candidates + track MVA outputs" (reference only): +0.000 ± 0.009, +0.005 ± 0.011,
  +0.006 ± 0.010. The raw track quantities and the full form of the start-radius head add nothing measurable on top of the
  fourth set.
- Within the fourth set, against the reference: 4/7/4/4 is 0.023 to 0.027 lower, 4/4/4/4 0.12 to 0.14 lower, "network, float"
  equal within errors (and +0.015 to +0.025 above 4/7/4/4, errors 0.011 to 0.012); 6/7/4/4, 4/7/4/6 and 4/7/6/4 are equal to
  4/7/4/4 within about one error (-0.012 to +0.010).

The blocks do not add up exactly across the tables, as expected: each difference compares separately trained taggers, and
the track-quality heads are worth less next to the raw track quantities than next to the candidates alone (and the reverse).

## Choices, and what was not done

- The start-radius head in "candidates + track MVA outputs" is the reduced form at every point, also at the reference, so
  that the points compare like with like; the full form enters only in the last input set, reference only.
- IIII is trained for the reference only (a quantization scenario does not change outer-tracker-only tracks; the run folders
  of the quantization scenarios take those trainings from the reference).
- "candidates + track-quality heads" was trained from the stored jet inputs of each point: nothing rebuilt, no head retrained.
- Value errors are the event bootstrap of the value alone; difference errors add the trial spread of both sides. Many
  trainings rest on exactly three kept trials of ten or twenty (table at the end), so the trial spread is itself coarse.
- Not done: the eight remaining intermediate points of the scan from 4/7/4/4, the three unquantized end points with the two
  candidate-based sets, "+ track quantities, heads and start radius" for the quantization scenarios (the full-form head
  does not exist for them).
- SmartPixels angles are placeholders: no design conclusion from any number here.
