# Jet tagger retrained with tracks shifted by a quantization scenario: first pass, prompt collection

2026-11-14. Seven runs, 2026-11-13 23:14 to 2026-11-14 10:02 local, all clean (exit 0, no restart, every tagger
training with at least three kept trials). Method, sample, working point and caveats: `../../RUNSHEET_tagger_prompt.md`.
Outputs: `/Volumes/WDMac/smartpixels_scratch/tagger_slimtier_prompt/<run>/results_ttbar/`; the numbers below:
`~/smartpixels/scratch_local/spixbits/checks/tagger_first_pass_summary.json`.

What is compared: for AAAA, AAAI, IAAA and each set of tagger inputs, the retrained tagger of a quantization
scenario against the retrained tagger of "unquantized, no cluster limit" (run 1), on the same 1,693 test events (about 2,810 b,
3,220 light-quark test jets per detector scenario). b efficiency at the 10 % light-jet fake rate of each tagger
itself (best three trials averaged), and the b-against-light AUC. Errors: event bootstrap and trial spread of both
taggers in quadrature — the bootstrap is not paired between runs although the test events are the same, so these
errors are on the large side. IIII (no SmartPixels layers; 0.331 / 0.293 / 0.295 for the three input sets) is the
same in every run.

## b efficiency at the 10 % light-jet fake rate: value (change from "unquantized, no cluster limit")

| quantization scenario x/y/α/β | tagger inputs | AAAA | AAAI | IAAA |
|---|---|---|---|---|
| "unquantized, no cluster limit" | candidates only | 0.714 | 0.703 | 0.607 |
| | + track quantities | 0.772 | 0.779 | 0.674 |
| | + track quantities and heads | 0.763 | 0.776 | 0.675 |
| network float | candidates only | 0.705 (−0.010 ± 0.027) | 0.707 (+0.004 ± 0.022) | 0.612 (+0.005 ± 0.021) |
| | + track quantities | 0.777 (+0.005 ± 0.023) | 0.751 (−0.028 ± 0.049) | 0.681 (+0.007 ± 0.035) |
| | + track quantities and heads | 0.758 (−0.005 ± 0.021) | 0.754 (−0.022 ± 0.019) | 0.695 (+0.019 ± 0.021) |
| 6/6/0/4 | candidates only | 0.692 (−0.022 ± 0.023) | 0.677 (−0.026 ± 0.021) | 0.590 (−0.017 ± 0.025) |
| | + track quantities | 0.743 (−0.028 ± 0.027) | 0.730 (−0.048 ± 0.021) | 0.630 (−0.044 ± 0.022) |
| | + track quantities and heads | 0.741 (−0.022 ± 0.022) | 0.739 (−0.037 ± 0.015) | 0.645 (−0.030 ± 0.027) |
| 6/6/2/2 | candidates only | 0.697 (−0.017 ± 0.020) | 0.678 (−0.025 ± 0.021) | 0.570 (−0.037 ± 0.022) |
| | + track quantities | 0.738 (−0.034 ± 0.024) | 0.716 (−0.063 ± 0.023) | 0.610 (−0.063 ± 0.066) |
| | + track quantities and heads | 0.723 (−0.041 ± 0.019) | 0.763 (−0.013 ± 0.015) | 0.618 (−0.058 ± 0.037) |
| 5/5/3/3 | candidates only | 0.633 (−0.082 ± 0.024) | 0.645 (−0.058 ± 0.019) | 0.530 (−0.078 ± 0.022) |
| | + track quantities | 0.704 (−0.068 ± 0.024) | 0.656 (−0.122 ± 0.067) | 0.574 (−0.100 ± 0.024) |
| | + track quantities and heads | 0.661 (−0.102 ± 0.035) | 0.710 (−0.066 ± 0.022) | 0.604 (−0.071 ± 0.024) |
| 4/4/4/4 | candidates only | 0.553 (−0.161 ± 0.038) | 0.541 (−0.163 ± 0.025) | 0.465 (−0.143 ± 0.026) |
| | + track quantities | 0.620 (−0.151 ± 0.041) | 0.592 (−0.186 ± 0.043) | 0.577 (−0.097 ± 0.031) |
| | + track quantities and heads | 0.635 (−0.128 ± 0.024) | 0.642 (−0.133 ± 0.021) | 0.586 (−0.089 ± 0.048) |

## b-against-light AUC: value (change from "unquantized, no cluster limit")

| quantization scenario | tagger inputs | AAAA | AAAI | IAAA |
|---|---|---|---|---|
| "unquantized, no cluster limit" | candidates only · + track quantities · + heads | 0.885 · 0.906 · 0.895 | 0.884 · 0.907 · 0.904 | 0.842 · 0.862 · 0.857 |
| network float | candidates only | 0.881 (−0.004 ± 0.012) | 0.881 (−0.003 ± 0.009) | 0.842 (−0.001 ± 0.008) |
| | + track quantities | 0.902 (−0.004 ± 0.012) | 0.891 (−0.016 ± 0.024) | 0.861 (0.000 ± 0.018) |
| | + track quantities and heads | 0.900 (+0.006 ± 0.009) | 0.895 (−0.009 ± 0.007) | 0.872 (+0.015 ± 0.008) |
| 6/6/0/4 | candidates only | 0.876 (−0.010 ± 0.010) | 0.875 (−0.009 ± 0.008) | 0.835 (−0.007 ± 0.010) |
| | + track quantities | 0.894 (−0.012 ± 0.013) | 0.891 (−0.015 ± 0.009) | 0.852 (−0.010 ± 0.010) |
| | + track quantities and heads | 0.889 (−0.006 ± 0.008) | 0.889 (−0.015 ± 0.008) | 0.855 (−0.002 ± 0.011) |
| 6/6/2/2 | candidates only | 0.871 (−0.015 ± 0.008) | 0.871 (−0.013 ± 0.009) | 0.829 (−0.013 ± 0.008) |
| | + track quantities | 0.890 (−0.016 ± 0.013) | 0.879 (−0.028 ± 0.009) | 0.835 (−0.026 ± 0.035) |
| | + track quantities and heads | 0.884 (−0.011 ± 0.007) | 0.892 (−0.011 ± 0.007) | 0.844 (−0.013 ± 0.015) |
| 5/5/3/3 | candidates only | 0.857 (−0.029 ± 0.010) | 0.857 (−0.027 ± 0.008) | 0.809 (−0.033 ± 0.008) |
| | + track quantities | 0.876 (−0.030 ± 0.012) | 0.858 (−0.049 ± 0.036) | 0.817 (−0.045 ± 0.011) |
| | + track quantities and heads | 0.859 (−0.036 ± 0.011) | 0.875 (−0.028 ± 0.007) | 0.836 (−0.021 ± 0.010) |
| 4/4/4/4 | candidates only | 0.823 (−0.063 ± 0.015) | 0.820 (−0.064 ± 0.010) | 0.781 (−0.061 ± 0.012) |
| | + track quantities | 0.842 (−0.064 ± 0.020) | 0.829 (−0.077 ± 0.014) | 0.818 (−0.044 ± 0.014) |
| | + track quantities and heads | 0.842 (−0.053 ± 0.009) | 0.847 (−0.056 ± 0.008) | 0.826 (−0.032 ± 0.022) |

## Reading

1. **The b-tagging loss follows the y bits, as the track d0 resolution does.** With every set of tagger inputs:
   network float is compatible with "unquantized, no cluster limit" (changes within about one error); 6 bits in y (6/6/0/4 and
   6/6/2/2) costs 0.02–0.06 in b efficiency and about 0.01–0.03 in AUC; 5 bits (5/5/3/3) 0.06–0.12 and 0.02–0.05;
   4 bits (4/4/4/4) 0.09–0.19 and 0.03–0.08. The d0 width of the tracks at those points is 35 µm today, about 43 µm at
   6 bits, 52 µm at 5 bits, 69 µm at 4 bits (AAAA).
2. **Even at 4/4/4/4 the SmartPixels detector scenarios stay far above IIII**: b efficiency 0.55–0.64 against 0.29–0.33.
3. **6/6/0/4 and 6/6/2/2 are not separated**: their differences (up to 0.03 in efficiency in single entries) are within
   the errors; the two angle bits of 6/6/2/2 against the 4 bending-angle bits of 6/6/0/4 show no effect on the tagger
   here. The angles are placeholders, so this says nothing final about real angles.
4. **The candidates-only tagger loses as much as the others** (4/4/4/4: −0.14 to −0.16). It reads no track quantity
   directly: it sees the quantization only through the candidate's own dxy and z0, which are re-derived from the
   shifted track. So with candidates left as today that tagger would not change at all — the open question to the
   physicist decides exactly this.
5. **The track-quality heads still add nothing visible** on top of the track quantities, in any quantization scenario
   (e.g. 4/4/4/4, AAAA: 0.620 with track quantities, 0.635 with heads as well, errors 0.02–0.04). The two "implemented
   now" runs — heads from the replay on the enlarged sample against heads from the nano's own columns — agree
   (0.763 / 0.776 / 0.675 against 0.771 / 0.770 / 0.674).
6. **AAAI 6/6/2/2 (the scenario with the emulation's two largest width misses) does not stand out**: −0.025 / −0.063 /
   −0.013 against −0.017 / −0.034 / −0.041 in AAAA.

## Limits

- Single entries carry errors of 0.02–0.07; trends across the four y-bit points are the robust statement, not single
  differences. Three to seven trials are kept per tagger training (of 10 or 20; the screen drops the rest), so the
  trial spread rests on few trials.
- The errors in the two tables above are not from a bootstrap paired between runs; the paired ones are in the section below.
- TTbar only; tracks shifted one by one (ruled acceptable); which candidates and jets exist, their pT, η, φ, the PUPPI
  weights and the primary vertex are today's in every run.
- 6/6/2/2 in AAAI at pT ≥ 5 GeV is emulated 13–15 % too wide (the run sheet's table); its tagger numbers are, if
  anything, slightly pessimistic.
- The third input set is labelled "+ stored track heads" in the summaries and PDFs written during the pass; on the prompt
  collection these are heads computed off-line, and the label is "+ track-quality heads" from 2026-11-14 on.

## Errors with the bootstrap paired between runs (added 2026-11-14)

`analyze.py --paired-with <reference run>` compares each tagger training of a quantization scenario with the same
training of "unquantized, no cluster limit" on the same test events and the same bootstrap replicates. The differences are those of
the tables above; the errors change: the event-bootstrap part falls to 0.007–0.013 in b efficiency (0.002–0.004 in
AUC), and the total is then set by the spread between trials (3–7 kept per tagger training). Each entry: change of the b
efficiency at the 10 % light-jet fake rate ± total error (event bootstrap alone).

| quantization scenario | tagger inputs | AAAA | AAAI | IAAA |
|---|---|---|---|---|
| network float | candidates only | −0.010 ± 0.022 (0.010) | +0.004 ± 0.018 (0.007) | +0.005 ± 0.014 (0.009) |
|  | + track quantities | +0.005 ± 0.020 (0.007) | −0.028 ± 0.048 (0.009) | +0.007 ± 0.031 (0.009) |
|  | + track quantities and heads | −0.005 ± 0.017 (0.007) | −0.022 ± 0.015 (0.008) | +0.019 ± 0.015 (0.009) |
| 6/6/0/4 | candidates only | −0.022 ± 0.019 (0.010) | −0.026 ± 0.016 (0.010) | −0.017 ± 0.020 (0.010) |
|  | + track quantities | −0.028 ± 0.024 (0.008) | −0.048 ± 0.017 (0.010) | −0.044 ± 0.017 (0.009) |
|  | + track quantities and heads | −0.022 ± 0.018 (0.009) | −0.037 ± 0.010 (0.007) | −0.030 ± 0.022 (0.009) |
| 6/6/2/2 | candidates only | −0.017 ± 0.014 (0.010) | −0.025 ± 0.016 (0.008) | −0.037 ± 0.016 (0.011) |
|  | + track quantities | −0.034 ± 0.021 (0.008) | −0.063 ± 0.020 (0.011) | −0.063 ± 0.065 (0.010) |
|  | + track quantities and heads | −0.041 ± 0.014 (0.008) | −0.013 ± 0.010 (0.007) | −0.058 ± 0.035 (0.011) |
| 5/5/3/3 | candidates only | −0.082 ± 0.020 (0.012) | −0.058 ± 0.014 (0.010) | −0.078 ± 0.017 (0.012) |
|  | + track quantities | −0.068 ± 0.021 (0.008) | −0.122 ± 0.066 (0.011) | −0.100 ± 0.020 (0.012) |
|  | + track quantities and heads | −0.102 ± 0.033 (0.009) | −0.066 ± 0.019 (0.008) | −0.071 ± 0.020 (0.010) |
| 4/4/4/4 | candidates only | −0.161 ± 0.036 (0.013) | −0.163 ± 0.022 (0.013) | −0.143 ± 0.023 (0.011) |
|  | + track quantities | −0.151 ± 0.039 (0.012) | −0.186 ± 0.042 (0.013) | −0.097 ± 0.027 (0.013) |
|  | + track quantities and heads | −0.128 ± 0.020 (0.010) | −0.133 ± 0.018 (0.010) | −0.089 ± 0.046 (0.012) |

With these errors: 4/4/4/4 and 5/5/3/3 are below "unquantized, no cluster limit" in every entry by 3 to 7 errors (except the entries
with a large trial spread: 5/5/3/3 AAAI "+ track quantities" and 4/4/4/4 IAAA with heads); 6/6/0/4 and 6/6/2/2 are below it
by 1 to 4 errors; network float stays compatible with it. The reading above does not change. Numbers:
`~/smartpixels/scratch_local/spixbits/checks/tagger_first_pass_paired.json`; per run `paired_vs_implemented_now_refheads_enlarged.json`
in its folder.

## Measured times

| run | wall time |
|---|---|
| "unquantized, no cluster limit", enlarged reference heads (12 tagger trainings) | 1 h 38 min |
| "unquantized, no cluster limit", per-detector-scenario heads (3) | 59 min |
| 4/4/4/4 (9; three needed 10 further trials) | 1 h 56 min |
| 6/6/0/4 (9) | 1 h 30 min |
| 6/6/2/2 (9) | 1 h 26 min |
| 5/5/3/3 (9; two needed 10 further trials) | 1 h 50 min |
| network float (9) | 1 h 30 min |

Total 10 h 48 min (the run sheet's scaled estimate was 15.5 h). Docker was running for every run (the lane's normal
check); no WDMac loss; the internal disk stayed at 15–16 GB free.
