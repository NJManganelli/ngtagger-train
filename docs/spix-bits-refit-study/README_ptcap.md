# SmartPixels output bits and the L1 track refit: results

> Until 2026-11-17 the reference now written "unquantized, no cluster limit" was called "implemented now". It is the refit as the CMSSW code runs it: nothing quantized, position error using the cluster size, every cluster available, no cap of three per sub-area.

**This is the final write-up of the study.** At most three clusters per 2.4 mm sub-area are sent, the three of highest pT, the pT taken from the bending angle assuming d0 = 0. The first scan, with the three chosen at random, is kept as a record in `README.md`; the two are compared on the same tracks in section 6a and in `results/compare_ptcap_vs_first_scan.md`.

Made 2026-11-13 00:14 CST (machine-local time) from the scan units that existed then. The scan was complete. Specification: `PLAN.md`. Re-make at any time: `python eval_refitq/spixbits/analysis/run_all.py` in the worktree `ngtagger-train-spixbits` (branch `spixbits`).

| detector scenario | quantization scenarios complete on all five scan files (of 123) | quantization scenarios present on some files only |
|---|---|---|
| AAAA | 123 | 0 |
| AAAI | 123 | 0 |
| IAAA | 123 | 0 |

Conventions. Everything is in the SmartPixels frame: **x** along the 50 µm pitch (z in the barrel, radial on discs; drives z0), **y** along the 12.5 µm pitch (r-φ; drives d0), **α** the angle along x, **β** the angle along y, the bending angle. An allocation is written x/y/α/β in bits; F = float, 0 = not sent. Positions are an offset inside the 2.4 mm sub-area (or the 9.6 mm whole sensor, which has the step of a sub-area code with two bits fewer). Widths are 68 % of |delivered − true| about zero, in µm, on a fixed population (outer-tracker tracks of the prompt refitted collection with a tracking particle, pT ≥ 2 GeV, |η| < 2.4; a track whose refit does not run keeps its outer-tracker values). Scan files 5, 7, 8, 9, 10 (500 TTbar events per detector scenario). Bands: paired bootstrap by event, 1,000 replicas, the same event weights in every quantization scenario and detector scenario. **Results are in-sample and the angles are placeholders** (the network on barrel and discs, a CNN stand-in for clusters without angle truth).

## 1. Headline

Prompt tracks, 68 % half-width in µm (ratio to "unquantized, no cluster limit" of the same detector scenario). In-sample; placeholder angles.

| quantization scenario (x/y/α/β bits) | AAAA d0 | AAAI d0 | IAAA d0 | AAAA z0 | AAAI z0 | IAAA z0 |
|---|---|---|---|---|---|---|
| unquantized, no cluster limit (F/F/F/F) | 34.6 (1.00) | 34.6 (1.00) | 81.0 (1.00) | 82.2 (1.00) | 82.4 (1.00) | 183.1 (1.00) |
| network, float (F/F/F/F) | 35.5 (1.02) | 35.6 (1.03) | 81.7 (1.01) | 83.6 (1.02) | 84.1 (1.02) | 183.2 (1.00) |
| 4/4/4/4, sub-area (4/4/4/4) | 76.6 (2.21) | 78.3 (2.26) | 128.7 (1.59) | 116.5 (1.42) | 120.4 (1.46) | 227.6 (1.24) |
| 4/4/4/4, whole sensor (4/4/4/4) | 181.4 (5.24) | 183.5 (5.30) | 253.1 (3.12) | 250.3 (3.04) | 254.5 (3.09) | 399.7 (2.18) |
| bending-angle only 6/6/0/4, sub-area (6/6/0/4) | 43.2 (1.25) | 43.6 (1.26) | 89.4 (1.10) | 86.7 (1.05) | 87.9 (1.07) | 187.3 (1.02) |
| bending-angle only 6/6/0/4, whole sensor (6/6/0/4) | 77.1 (2.23) | 78.8 (2.28) | 129.3 (1.60) | 117.6 (1.43) | 121.6 (1.48) | 229.4 (1.25) |
| bending-angle only, float (F/F/0/F) (F/F/0/F) | 35.5 (1.02) | 35.7 (1.03) | 81.8 (1.01) | 84.1 (1.02) | 84.8 (1.03) | 184.1 (1.01) |

AAAA, the eleven 16-bit allocations ordered by d0 width (d0 / z0 in µm): 8/8/0/0 (x 9.375 µm, y 9.375 µm): 36.4 / 84.7; 4/7/2/3 (x 150 µm, y 18.75 µm): 37.1 / 115.8; 5/7/2/2 (x 75 µm, y 18.75 µm): 37.4 / 94.5; 6/7/0/3 (x 37.5 µm, y 18.75 µm): 37.5 / 87.0; 7/7/0/2 (x 18.75 µm, y 18.75 µm): 37.7 / 85.2; 4/6/3/3 (x 150 µm, y 37.5 µm): 42.8 / 116.2; 5/6/2/3 (x 75 µm, y 37.5 µm): 43.0 / 94.0; 6/6/2/2 (x 37.5 µm, y 37.5 µm): 43.2 / 86.9; bending-angle only 6/6/0/4, sub-area: 43.2 / 86.7; 5/5/3/3 (x 75 µm, y 75 µm): 54.7 / 94.3; 4/4/4/4, sub-area: 76.6 / 116.5.

AAAI, the eleven 16-bit allocations ordered by d0 width (d0 / z0 in µm): 8/8/0/0 (x 9.375 µm, y 9.375 µm): 36.5 / 85.9; 4/7/2/3 (x 150 µm, y 18.75 µm): 37.5 / 119.7; 5/7/2/2 (x 75 µm, y 18.75 µm): 37.7 / 96.0; 6/7/0/3 (x 37.5 µm, y 18.75 µm): 37.8 / 88.0; 7/7/0/2 (x 18.75 µm, y 18.75 µm): 37.9 / 85.8; 4/6/3/3 (x 150 µm, y 37.5 µm): 43.1 / 119.4; 5/6/2/3 (x 75 µm, y 37.5 µm): 43.4 / 95.9; 6/6/2/2 (x 37.5 µm, y 37.5 µm): 43.5 / 87.9; bending-angle only 6/6/0/4, sub-area: 43.6 / 87.9; 5/5/3/3 (x 75 µm, y 75 µm): 55.3 / 95.8; 4/4/4/4, sub-area: 78.3 / 120.4.

IAAA, the eleven 16-bit allocations ordered by d0 width (d0 / z0 in µm): 8/8/0/0 (x 9.375 µm, y 9.375 µm): 83.1 / 186.5; 4/7/2/3 (x 150 µm, y 18.75 µm): 83.6 / 231.1; 6/7/0/3 (x 37.5 µm, y 18.75 µm): 83.8 / 188.5; 5/7/2/2 (x 75 µm, y 18.75 µm): 84.0 / 198.8; 7/7/0/2 (x 18.75 µm, y 18.75 µm): 84.2 / 186.0; 4/6/3/3 (x 150 µm, y 37.5 µm): 89.2 / 229.8; 5/6/2/3 (x 75 µm, y 37.5 µm): 89.3 / 198.7; bending-angle only 6/6/0/4, sub-area: 89.4 / 187.3; 6/6/2/2 (x 37.5 µm, y 37.5 µm): 89.7 / 187.9; 5/5/3/3 (x 75 µm, y 75 µm): 102.6 / 197.2; 4/4/4/4, sub-area: 128.7 / 227.6.

Bits needed to stay within +10 % of "network, float", one output at a time with the others float (sub-area bits for positions; whole sensor = +2): prompt total / design number over six prompt cells.

| output (read on) | AAAA | AAAI | IAAA |
|---|---|---|---|
| y (d0) | 7 (median 7) / 9 | 7 (median 7) / 9 | 6 (median 6) / 8 |
| x (z0) | 6 (median 6) / 7 | 6 (median 6) / 7 | 5 (median 5) / 7 |
| β, bending angle (d0) | not sent passes / not sent | not sent passes / not sent | not sent passes / not sent |
| α (z0) | not sent passes / not sent | not sent passes / not sent | not sent passes / not sent |

## 1a. Conclusions

**What a coarse cluster costs (prompt tracks, 68 % half-width, against the reference with nothing quantized and no cluster limit).**
- 16-bit cluster 4/4/4/4 with positions inside the 2.4 mm sub-area (150 µm steps): d0 AAAA: 35 → 77 µm (× 2.21); AAAI: 35 → 78 µm (× 2.26); IAAA: 81 → 129 µm (× 1.59). z0 AAAA: 82 → 117 µm (× 1.42); AAAI: 82 → 120 µm (× 1.46); IAAA: 183 → 228 µm (× 1.24).
- The same 4/4/4/4 over the whole 9.6 mm sensor (600 µm steps): d0 AAAA: 35 → 181 µm (× 5.24); AAAI: 35 → 184 µm (× 5.30); IAAA: 81 → 253 µm (× 3.12). z0 AAAA: 82 → 250 µm (× 3.04); AAAI: 82 → 254 µm (× 3.09); IAAA: 183 → 400 µm (× 2.18).
- Bending-angle only 6/6/0/4 inside the sub-area (37.5 µm steps, no α): d0 AAAA: 35 → 43 µm (× 1.25); AAAI: 35 → 44 µm (× 1.26); IAAA: 81 → 89 µm (× 1.10). z0 AAAA: 82 → 87 µm (× 1.05); AAAI: 82 → 88 µm (× 1.07); IAAA: 183 → 187 µm (× 1.02). Over the whole sensor (150 µm steps): d0 AAAA: 35 → 77 µm (× 2.23); AAAI: 35 → 79 µm (× 2.28); IAAA: 81 → 129 µm (× 1.60).
- The cost is largest where today's resolution is best: central tracks with pT ≥ 5 GeV lose the largest factor (cell tables below); in IAAA, where today's d0 width is already 2.3 × that of AAAA, the same steps cost a smaller factor.

**Why it moves: precision, not hit choice.**
- With the clusters held to those "unquantized, no cluster limit" accepted, 4/4/4/4 already gives × 2.21 in d0 (AAAA); letting the refit choose its own clusters adds × 0.999. On the whole sensor the hit-choice part is × 1.031 and the wrong-cluster share on the innermost surface rises from 2.3 % to 6.0 %.
- Coarser positions do not lose the correct cluster more often: the search window is widened by the quantization variance, and the correct cluster on the innermost surface is attached on 91.1 % of tracks with float positions and 93.0 % at 4/4/4/4 (AAAA).

**The network's angles at float precision change little.**
- "network, float" against "unquantized, no cluster limit": d0 AAAA: × 1.02; AAAI: × 1.03; IAAA: × 1.01; z0 AAAA: × 1.02; AAAI: × 1.02; IAAA: × 1.00. In AAAA the position error without cluster size alone gives × 1.013 in d0, and the cap of three clusters per sub-area removes 1.5 % of the correct clusters on barrel layer 1. The new angle-table recipe alone changes nothing measurable (× 1.001).
- Dropping α at float precision (bending-angle only, float): d0 AAAA: × 1.000; AAAI: × 1.003; IAAA: × 1.001 against "network, float". These angles are placeholders (the network on barrel and discs, a CNN stand-in for clusters without angle truth): this is reported, not a statement about the real sensor.

**One output at a time (bits needed to stay within +10 % of "network, float", today's position base).**
- y (12.5 µm pitch, read on d0): AAAA: prompt total 7 (median 7); design number over six cells 9, with the forward |η| ranges pooled 8; AAAI: prompt total 7 (median 7); design number over six cells 9, with the forward |η| ranges pooled 8; IAAA: prompt total 6 (median 6); design number over six cells 8, with the forward |η| ranges pooled 8 (sub-area bits; whole sensor = +2).
- x (50 µm pitch, read on z0): AAAA: prompt total 6 (median 6); design number over six cells 7, with the forward |η| ranges pooled 7; AAAI: prompt total 6 (median 6); design number over six cells 7, with the forward |η| ranges pooled 7; IAAA: prompt total 5 (median 5); design number over six cells 7, with the forward |η| ranges pooled 7 (sub-area bits; whole sensor = +2).
- β, the bending angle (read on d0): AAAA: prompt total not sent passes; design number over six cells not sent, with the forward |η| ranges pooled not sent; AAAI: prompt total not sent passes; design number over six cells not sent, with the forward |η| ranges pooled not sent; IAAA: prompt total not sent passes; design number over six cells not sent, with the forward |η| ranges pooled not sent.
- α (read on z0): AAAA: prompt total not sent passes; design number over six cells not sent, with the forward |η| ranges pooled not sent; AAAI: prompt total not sent passes; design number over six cells not sent, with the forward |η| ranges pooled not sent; IAAA: prompt total not sent passes; design number over six cells not sent, with the forward |η| ranges pooled not sent.
- Reading of the angle rows: with float positions, the 68 % widths of prompt tracks move by well under 1 % whether α or β is sent at 2-7 bits or not at all, so the +10 % rule passes even for "not sent". This is a statement about this replay and this quantity only: the angles are placeholders, the skip prices are not re-derived, and the widths of prompt tracks are not where angles are expected to act (hit choice, tails, displaced tracks and the track-MVA heads; the scan tables give attachment, wrong-cluster shares and tails per point). It is reported, not a case for dropping an angle.
- y down-scan, AAAA, d0 ÷ "network, float": 600 µm × 4.89, 300 µm × 3.26, 150 µm × 2.18, 75 µm × 1.55, 37.5 µm × 1.22, 18.8 µm × 1.06, 9.38 µm × 1.02, 4.69 µm × 1.01, 2.34 µm × 1.00.
- x down-scan, AAAA, z0 ÷ "network, float": 600 µm × 2.89, 300 µm × 1.91, 150 µm × 1.39, 75 µm × 1.13, 37.5 µm × 1.04, 18.8 µm × 1.01, 9.38 µm × 1.00.
- beta down-scan, AAAA, d0 ÷ "network, float": not sent × 1.001, 2 bits × 1.000, 3 bits × 1.000, 4 bits × 1.000, 5 bits × 0.998, 6 bits × 0.999, 7 bits × 0.999.
- alpha down-scan, AAAA, z0 ÷ "network, float": not sent × 1.005, 2 bits × 1.003, 3 bits × 1.002, 4 bits × 0.999, 5 bits × 1.000, 6 bits × 1.000, 7 bits × 1.000.

**Up from the 4/4/4/4 floor, one output at a time towards the unquantized limit, the other three held at 4 bits (bits needed to stay within +10 % of the unquantized end point of the same output).**
- y (read on d0): AAAA: prompt total 7 (median 7); design number over six cells 9; AAAI: prompt total 7 (median 7); design number over six cells 9; IAAA: prompt total 6 (median 6); design number over six cells 8.
- x (read on z0): AAAA: prompt total 6 (median 6); design number over six cells 7; AAAI: prompt total 6 (median 6); design number over six cells 7; IAAA: prompt total 5 (median 5); design number over six cells 7.
- β (read on d0): AAAA: prompt total not sent passes; design number over six cells not sent; AAAI: prompt total not sent passes; design number over six cells not sent; IAAA: prompt total not sent passes; design number over six cells not sent.
- α (read on z0): AAAA: prompt total not sent passes; design number over six cells not sent; AAAI: prompt total not sent passes; design number over six cells not sent; IAAA: prompt total not sent passes; design number over six cells not sent.
- y up-scan, AAAA, d0 in µm: 600 µm: 176.2, 300 µm: 115.1, 150 µm: 76.6, 75 µm: 54.5, 37.5 µm: 42.7, 18.8 µm: 37.1, 9.38 µm: 35.6, 4.69 µm: 35.2, 2.34 µm: 35.0, 1.17 µm: 35.0, unquantized: 35.0.
- x up-scan, AAAA, z0 in µm: 600 µm: 242.4, 300 µm: 160.4, 150 µm: 116.5, 75 µm: 95.5, 37.5 µm: 88.3, 18.8 µm: 86.3, 9.38 µm: 86.0, 4.69 µm: 85.9, unquantized: 85.8.
- beta up-scan, AAAA, d0 in µm: not sent: 76.8, 2 bits: 76.7, 3 bits: 76.7, 4 bits: 76.6, 5 bits: 76.6, 6 bits: 76.6, 7 bits: 76.6, unquantized: 76.6.
- alpha up-scan, AAAA, z0 in µm: not sent: 117.6, 2 bits: 117.2, 3 bits: 116.9, 4 bits: 116.5, 5 bits: 116.4, 6 bits: 116.4, 7 bits: 116.4, unquantized: 116.4.

**Bending-angle-only family (from 6/6/0/4; comparison only, a one-angle refit may not be implementable).**
- AAAA: bits needed against "bending-angle only, float": β (x = y at 6 bits) more than 7 bits (ratio at 7 bits 1.217, upper 90 % bound 1.223); x = y (β at 4 bits) for d0 7 (median 7), for z0 6 (median 6). d0 by β bits: 2: 43.3 µm, 3: 43.1 µm, 4: 43.2 µm, 5: 43.2 µm, 6: 43.2 µm, 7: 43.2 µm; d0 by x = y bits: 4: 77.1 µm, 5: 54.8 µm, 6: 43.2 µm, 7: 37.5 µm, 8: 36.1 µm.
- AAAI: bits needed against "bending-angle only, float": β (x = y at 6 bits) more than 7 bits (ratio at 7 bits 1.223, upper 90 % bound 1.230); x = y (β at 4 bits) for d0 7 (median 7), for z0 6 (median 6). d0 by β bits: 2: 43.7 µm, 3: 43.6 µm, 4: 43.6 µm, 5: 43.6 µm, 6: 43.6 µm, 7: 43.6 µm; d0 by x = y bits: 4: 78.8 µm, 5: 55.6 µm, 6: 43.6 µm, 7: 37.8 µm, 8: 36.2 µm.
- IAAA: bits needed against "bending-angle only, float": β (x = y at 6 bits) 4 (median 2); x = y (β at 4 bits) for d0 6 (median 6), for z0 5 (median 5). d0 by β bits: 2: 89.7 µm, 3: 89.5 µm, 4: 89.4 µm, 5: 89.4 µm, 6: 89.5 µm, 7: 89.4 µm; d0 by x = y bits: 4: 129.3 µm, 5: 102.9 µm, 6: 89.4 µm, 7: 83.6 µm, 8: 82.5 µm.
- The β reading is taken against a reference with float positions, so "more than 7 bits" there measures the 37.5 µm position steps of the family, which no number of β bits can recover; the d0 values by β bits show what β itself changes.

**Controls.**
- AAAA, d0 (z0) of the control ÷ its base quantization scenario: v3 window unchanged at 4/4/4/4 × 1.005 (× 1.007), at 6/6/0/4 × 1.001 (× 1.003); flagged angles unusable at 4/4/4/4 × 1.000 (× 1.001), at 6/6/0/4 × 1.001 (× 1.002); all clusters sent: network, float × 0.988 (× 0.987), 4/4/4/4 × 0.992 (× 0.990), 4/4/4/4 whole sensor × 0.992 (× 0.992); one global angle range at 4/4/4/4 × 1.002 (× 0.998); no angles at all with float positions ÷ network, float × 1.007 (× 1.013).
- AAAA, Gaussian noise against quantization at equal single-hit variance (RMS on forced refits): no comparison beyond max(3 %, 3 sd).
- AAAI, d0 (z0) of the control ÷ its base quantization scenario: v3 window unchanged at 4/4/4/4 × 1.003 (× 1.005), at 6/6/0/4 × 1.002 (× 1.002); flagged angles unusable at 4/4/4/4 × 1.000 (× 1.001), at 6/6/0/4 × 1.000 (× 1.001); all clusters sent: network, float × 0.987 (× 0.985), 4/4/4/4 × 0.992 (× 0.988), 4/4/4/4 whole sensor × 0.993 (× 0.991); one global angle range at 4/4/4/4 × 1.003 (× 1.001); no angles at all with float positions ÷ network, float × 1.012 (× 1.018).
- AAAI, Gaussian noise against quantization at equal single-hit variance (RMS on forced refits): no comparison beyond max(3 %, 3 sd).
- IAAA, d0 (z0) of the control ÷ its base quantization scenario: v3 window unchanged at 4/4/4/4 × 1.002 (× 1.003), at 6/6/0/4 × 1.001 (× 1.002); flagged angles unusable at 4/4/4/4 × 1.000 (× 0.998), at 6/6/0/4 × 1.001 (× 1.002); all clusters sent: network, float × 1.000 (× 0.999), 4/4/4/4 × 1.000 (× 0.999), 4/4/4/4 whole sensor × 1.000 (× 1.000); one global angle range at 4/4/4/4 × 1.002 (× 1.001); no angles at all with float positions ÷ network, float × 1.008 (× 1.017).
- IAAA, Gaussian noise against quantization at equal single-hit variance (RMS on forced refits): no comparison beyond max(3 %, 3 sd).

**b/c daughters with pT ≥ 5 GeV: is the d0 loss of "network, float" the cap of three clusters per sub-area?**
- AAAA: d0 ÷ "unquantized, no cluster limit" in that cell: network, float 1.109 [1.081, 1.138] (17.3 µm against 15.6 µm); network, float with all clusters sent 1.051 [1.031, 1.077]; unquantized, no cluster limit, size-blind 1.014 [1.002, 1.037]; network, float on forced clusters 1.028. All sent ÷ capped: 0.948 [0.935, 0.967]. Cap at random ÷ this scan's cap: 1.011 [0.996, 1.027]; network, float with the cap at random 1.121 [1.088, 1.154]. For pT 2-5 GeV: network, float 1.031 [1.017, 1.066], all clusters sent 1.000 [0.984, 1.018].
- AAAI: d0 ÷ "unquantized, no cluster limit" in that cell: network, float 1.116 [1.086, 1.142] (17.6 µm against 15.8 µm); network, float with all clusters sent 1.043 [1.024, 1.069]; unquantized, no cluster limit, size-blind 1.025 [1.014, 1.052]; network, float on forced clusters 1.022. All sent ÷ capped: 0.935 [0.921, 0.957]. Cap at random ÷ this scan's cap: 0.994 [0.976, 1.006]; network, float with the cap at random 1.109 [1.076, 1.134]. For pT 2-5 GeV: network, float 1.031 [1.011, 1.065], all clusters sent 0.995 [0.974, 1.015].
- IAAA: d0 ÷ "unquantized, no cluster limit" in that cell: network, float 0.982 [0.967, 1.008] (32.5 µm against 33.1 µm); network, float with all clusters sent 0.979 [0.964, 1.004]; unquantized, no cluster limit, size-blind 0.963 [0.951, 0.989]; network, float on forced clusters 0.983. All sent ÷ capped: 0.997 [0.994, 1.001]. Cap at random ÷ this scan's cap: 1.006 [1.002, 1.016]; network, float with the cap at random 0.987 [0.974, 1.017]. For pT 2-5 GeV: network, float 1.012 [0.986, 1.028], all clusters sent 1.013 [0.986, 1.028].

**Allocations with 16 bits.**
- AAAA: smallest d0 width: 8/8/0/0 (x 9.375 µm, y 9.375 µm) (36.4 µm, × 1.05 of unquantized, no cluster limit; best in 100 % of replicas); smallest z0 width: 8/8/0/0 (x 9.375 µm, y 9.375 µm) (84.7 µm, × 1.03; best in 92 % of replicas).
- AAAI: smallest d0 width: 8/8/0/0 (x 9.375 µm, y 9.375 µm) (36.5 µm, × 1.06 of unquantized, no cluster limit; best in 100 % of replicas); smallest z0 width: 7/7/0/2 (x 18.75 µm, y 18.75 µm) (85.8 µm, × 1.04; best in 69 % of replicas).
- IAAA: smallest d0 width: 8/8/0/0 (x 9.375 µm, y 9.375 µm) (83.1 µm, × 1.03 of unquantized, no cluster limit; best in 93 % of replicas); smallest z0 width: 7/7/0/2 (x 18.75 µm, y 18.75 µm) (186.0 µm, × 1.02; best in 81 % of replicas).
- AAAA, one global angle range ÷ per-link ranges over the 10 allocations with angles: d0 0.999 to 1.003, z0 0.998 to 1.004 (largest d0 change: 5/6/2/3 (x 75 µm, y 37.5 µm)).
- AAAI, one global angle range ÷ per-link ranges over the 10 allocations with angles: d0 1.000 to 1.006, z0 1.001 to 1.005 (largest d0 change: 6/6/2/2 (x 37.5 µm, y 37.5 µm)).
- IAAA, one global angle range ÷ per-link ranges over the 10 allocations with angles: d0 0.999 to 1.003, z0 0.997 to 1.005 (largest d0 change: 4/7/2/3 (x 150 µm, y 18.75 µm)).

**Near full resolution (the network's positions are better than today's, which cannot be emulated by adding noise).**
- AAAA: d0 against y: interval only: 34.6 um (covariance forecast) to 35.5 um (measured stand-in); straight line, informational only: 35.1 um. z0 against x: interval only: 77.2 um (covariance forecast) to 83.6 um (measured stand-in); straight line, informational only: 81.4 um.
- AAAI: d0 against y: interval only: 34.7 um (covariance forecast) to 35.6 um (measured stand-in); straight line, informational only: 35.1 um. z0 against x: interval only: 77.6 um (covariance forecast) to 84.1 um (measured stand-in); straight line, informational only: 81.6 um.
- IAAA: d0 against y: model: 81.3 um, band 79.6-81.7 um; measured upper bound 81.7 um. z0 against x: interval only: 172.9 um (covariance forecast) to 183.2 um (measured stand-in); straight line, informational only: 180.4 um.

**Honesty of the errors.**
- Correct-hit pull RMS is inside 1 ± 0.15 in every fixed-point quantization scenario with all surfaces pooled; on the discs the angle pulls of "unquantized, no cluster limit" are 0.79 (β) and 0.83 (α) in AAAA, outside the range (with the network's angles: 0.96 and 0.86). The d0 and z0 pull RMS are outside 1 ± 0.15 already in "unquantized, no cluster limit" (AAAA: d0 1.18, z0 1.22; AAAI: d0 1.17, z0 1.21; IAAA: d0 1.11, z0 1.19) and every quantization scenario inherits this; by the letter of the plan every one carries the flag, so the flag does not single one out.

## 2. Fixed points

#### Fixed points across detector scenarios, prompt tracks: 68 % half-width in µm (ratio to "unquantized, no cluster limit" of the same detector scenario ± bootstrap sd)

| quantization scenario | x/y/α/β bits | AAAA d0 | AAAI d0 | IAAA d0 | AAAA z0 | AAAI z0 | IAAA z0 |
|---|---|---|---|---|---|---|---|
| unquantized, no cluster limit | F/F/F/F | 34.6 (1.000 ± 0.000) | 34.6 (1.000 ± 0.000) | 81.0 (1.000 ± 0.000) | 82.2 (1.000 ± 0.000) | 82.4 (1.000 ± 0.000) | 183.1 (1.000 ± 0.000) |
| unquantized, no cluster limit, size-blind | F/F/F/F | 35.1 (1.013 ± 0.002) | 35.2 (1.016 ± 0.002) | 81.6 (1.007 ± 0.002) | 82.7 (1.006 ± 0.002) | 83.3 (1.011 ± 0.002) | 184.0 (1.005 ± 0.002) |
| unquantized, no cluster limit, new angle table | F/F/F/F | 34.6 (1.001 ± 0.001) | 34.6 (1.000 ± 0.001) | 81.5 (1.006 ± 0.002) | 82.3 (1.001 ± 0.002) | 82.4 (1.000 ± 0.002) | 183.9 (1.004 ± 0.002) |
| network, float | F/F/F/F | 35.5 (1.024 ± 0.003) | 35.6 (1.027 ± 0.003) | 81.7 (1.008 ± 0.003) | 83.6 (1.017 ± 0.003) | 84.1 (1.021 ± 0.004) | 183.2 (1.000 ± 0.004) |
| 4/4/4/4, sub-area | 4/4/4/4 | 76.6 (2.212 ± 0.012) | 78.3 (2.260 ± 0.012) | 128.7 (1.588 ± 0.009) | 116.5 (1.417 ± 0.010) | 120.4 (1.461 ± 0.010) | 227.6 (1.243 ± 0.008) |
| 4/4/4/4, whole sensor | 4/4/4/4 | 181.4 (5.242 ± 0.032) | 183.5 (5.298 ± 0.030) | 253.1 (3.122 ± 0.019) | 250.3 (3.045 ± 0.024) | 254.5 (3.088 ± 0.024) | 399.7 (2.182 ± 0.016) |
| bending-angle only 6/6/0/4, sub-area | 6/6/0/4 | 43.2 (1.248 ± 0.006) | 43.6 (1.258 ± 0.006) | 89.4 (1.103 ± 0.005) | 86.7 (1.054 ± 0.005) | 87.9 (1.066 ± 0.005) | 187.3 (1.023 ± 0.005) |
| bending-angle only 6/6/0/4, whole sensor | 6/6/0/4 | 77.1 (2.229 ± 0.012) | 78.8 (2.275 ± 0.012) | 129.3 (1.596 ± 0.009) | 117.6 (1.430 ± 0.010) | 121.6 (1.476 ± 0.010) | 229.4 (1.252 ± 0.008) |
| bending-angle only, float (F/F/0/F) | F/F/0/F | 35.5 (1.025 ± 0.003) | 35.7 (1.030 ± 0.003) | 81.8 (1.009 ± 0.003) | 84.1 (1.022 ± 0.003) | 84.8 (1.029 ± 0.004) | 184.1 (1.005 ± 0.003) |

Run 2026-11-13 00:14 CST; scan files [5, 7, 8, 9, 10]; in-sample; the angles are placeholders.

#### AAAA: fixed points, prompt tracks (n = 73,135 of 84,148 in the population; 500 events)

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

#### AAAI: fixed points, prompt tracks (n = 73,135 of 84,148 in the population; 500 events)

Widths: 68 % of |delivered − true| about zero, µm, ± bootstrap sd. Ratios with 68 % paired bootstrap bands. x = along the 50 µm pitch (z in the barrel, drives z0); y = along the 12.5 µm pitch (r-φ, drives d0); β = bending angle.

| quantization scenario | x/y/α/β bits | d0 [µm] | z0 [µm] | d0 ÷ unquantized, no cluster limit | z0 ÷ unquantized, no cluster limit | d0 ÷ network, float | z0 ÷ network, float | refit fraction |
|---|---|---|---|---|---|---|---|---|
| unquantized, no cluster limit | F/F/F/F | 34.6 ± 0.2 | 82.4 ± 0.7 | 1.000 [1.000, 1.000] | 1.000 [1.000, 1.000] | 0.974 [0.972, 0.977] | 0.980 [0.977, 0.984] | 0.9996 |
| unquantized, no cluster limit, size-blind | F/F/F/F | 35.2 ± 0.2 | 83.3 ± 0.7 | 1.016 [1.014, 1.018] | 1.011 [1.008, 1.013] | 0.989 [0.988, 0.992] | 0.990 [0.988, 0.994] | 0.9996 |
| unquantized, no cluster limit, new angle table | F/F/F/F | 34.6 ± 0.2 | 82.4 ± 0.7 | 1.000 [0.999, 1.001] | 1.000 [0.998, 1.002] | 0.974 [0.972, 0.977] | 0.980 [0.977, 0.984] | 0.9997 |
| network, float | F/F/F/F | 35.6 ± 0.2 | 84.1 ± 0.7 | 1.027 [1.024, 1.029] | 1.021 [1.017, 1.024] | 1.000 [1.000, 1.000] | 1.000 [1.000, 1.000] | 0.9996 |
| 4/4/4/4, sub-area | 4/4/4/4 | 78.3 ± 0.3 | 120.4 ± 0.7 | 2.260 [2.247, 2.271] | 1.461 [1.451, 1.471] | 2.201 [2.191, 2.213] | 1.431 [1.422, 1.442] | 0.9996 |
| 4/4/4/4, whole sensor | 4/4/4/4 | 183.5 ± 0.7 | 254.5 ± 1.3 | 5.298 [5.271, 5.330] | 3.088 [3.063, 3.111] | 5.161 [5.137, 5.192] | 3.025 [2.999, 3.052] | 0.9999 |
| bending-angle only 6/6/0/4, sub-area | 6/6/0/4 | 43.6 ± 0.2 | 87.9 ± 0.6 | 1.258 [1.253, 1.265] | 1.066 [1.061, 1.072] | 1.226 [1.221, 1.232] | 1.044 [1.041, 1.051] | 0.9997 |
| bending-angle only 6/6/0/4, whole sensor | 6/6/0/4 | 78.8 ± 0.3 | 121.6 ± 0.7 | 2.275 [2.264, 2.287] | 1.476 [1.466, 1.486] | 2.216 [2.207, 2.228] | 1.445 [1.436, 1.457] | 0.9997 |
| bending-angle only, float (F/F/0/F) | F/F/0/F | 35.7 ± 0.2 | 84.8 ± 0.7 | 1.030 [1.027, 1.032] | 1.029 [1.025, 1.032] | 1.003 [1.002, 1.005] | 1.008 [1.006, 1.011] | 0.9997 |
| outer tracker only (no refit: the five-parameter track fed into the refit) | – | 587.6 ± 3.8 | 2183.2 ± 12.2 | – | – | – | – | – |

Outer-tracker track alone, same prompt tracks and definitions (corrected 2026-11-17: its d0 is a measurement, the track is a five-parameter fit): prompt share with |d0 − truth| > 100 µm 0.8443 ± 0.0014; d0 pull RMS 1.62, z0 pull RMS 1.32 (within ±5; shares beyond 5: 0.023, 0.019; median σ(d0) 351 µm, σ(z0) 1626 µm); b/c daughters against prompt, area under the curve: by |d0| 0.450 ± 0.006, by |d0|/σ(d0) 0.624 ± 0.006 (true |d0| < 200 µm: 0.364 ± 0.007, 0.550 ± 0.007). d0 residual = track minus particle, the two in the same sign convention (checked on the 1,872 tracks with |true d0| > 3 mm: correlation +0.75, same sign for 93 %).

Why it moved, and honesty of the errors. Precision effect = the quantization scenario's measurements and errors on the clusters "unquantized, no cluster limit" accepted, ÷ "unquantized, no cluster limit". Hit-choice effect = free-running ÷ that (in quantization scenarios with the cap of three clusters per sub-area it includes the cap). Attachment = share of prompt tracks with a crossing cluster on their innermost visited surface that accepted it. Pull RMS within ±5; hit pulls are the innovation pulls of accepted crossing clusters, all surfaces.

| quantization scenario | d0 precision | d0 hit choice | z0 precision | z0 hit choice | correct cluster attached, innermost | same clusters as unquantized, no cluster limit | hit pull RMS y / x / β / α | d0 pull RMS | z0 pull RMS |
|---|---|---|---|---|---|---|---|---|---|
| unquantized, no cluster limit | 1.000 [1.000, 1.000] | 1.000 [1.000, 1.000] | 1.000 [1.000, 1.000] | 1.000 [1.000, 1.000] | 0.9278 ± 0.0011 | 1.000 | 0.93 / 0.97 / 0.98 / 1.00 | 1.17 | 1.21 |
| unquantized, no cluster limit, size-blind | 1.018 [1.016, 1.020] | 0.998 [0.997, 0.999] | 1.010 [1.009, 1.013] | 1.000 [0.999, 1.001] | 0.9262 ± 0.0011 | 0.970 | 0.95 / 0.97 / 0.98 / 1.00 | 1.22 | 1.22 |
| unquantized, no cluster limit, new angle table | 1.000 [1.000, 1.000] | 1.000 [0.999, 1.001] | 0.999 [0.999, 1.000] | 1.001 [0.998, 1.002] | 0.9264 ± 0.0011 | 0.858 | 0.93 / 0.97 / 1.02 / 1.00 | 1.17 | 1.21 |
| network, float | 1.018 [1.016, 1.020] | 1.009 [1.006, 1.010] | 1.011 [1.008, 1.013] | 1.010 [1.006, 1.013] | 0.9124 ± 0.0012 | 0.727 | 0.95 / 0.97 / 1.05 / 0.98 | 1.22 | 1.22 |
| 4/4/4/4, sub-area | 2.244 [2.232, 2.255] | 1.007 [1.005, 1.009] | 1.461 [1.451, 1.470] | 1.000 [0.998, 1.003] | 0.9282 ± 0.0011 | 0.691 | 0.96 / 0.98 / 1.05 / 0.98 | 1.13 | 1.16 |
| 4/4/4/4, whole sensor | 5.117 [5.089, 5.145] | 1.035 [1.033, 1.038] | 2.980 [2.955, 3.002] | 1.036 [1.033, 1.039] | 0.9150 ± 0.0012 | 0.632 | 0.98 / 0.99 / 1.03 / 0.98 | 1.17 | 1.16 |
| bending-angle only 6/6/0/4, sub-area | 1.244 [1.238, 1.249] | 1.012 [1.010, 1.014] | 1.058 [1.053, 1.062] | 1.008 [1.005, 1.012] | 0.9152 ± 0.0012 | 0.716 | 0.95 / 0.97 / 1.04 / not used | 1.19 | 1.21 |
| bending-angle only 6/6/0/4, whole sensor | 2.244 [2.232, 2.255] | 1.014 [1.012, 1.016] | 1.461 [1.451, 1.470] | 1.010 [1.008, 1.014] | 0.9217 ± 0.0011 | 0.688 | 0.96 / 0.97 / 1.04 / not used | 1.14 | 1.17 |
| bending-angle only, float (F/F/0/F) | 1.018 [1.016, 1.020] | 1.011 [1.009, 1.014] | 1.010 [1.008, 1.012] | 1.018 [1.015, 1.022] | 0.9095 ± 0.0012 | 0.731 | 0.94 / 0.97 / 1.04 / not used | 1.22 | 1.23 |

By cell (six prompt cells; counts 31,437, 3,211, 19,682, 1,585, 16,225, 995): width in µm and, in brackets, ratio to "unquantized, no cluster limit".

| d0 [µm] | |eta| 0-1.1, pT 2-5 GeV | |eta| 0-1.1, pT >= 5 GeV | |eta| 1.1-1.8, pT 2-5 GeV | |eta| 1.1-1.8, pT >= 5 GeV | |eta| 1.8-2.4, pT 2-5 GeV | |eta| 1.8-2.4, pT >= 5 GeV |
|---|---|---|---|---|---|---|
| unquantized, no cluster limit | 26.5 (1.000 ± 0.000) | 12.7 (1.000 ± 0.000) | 40.1 (1.000 ± 0.000) | 18.1 (1.000 ± 0.000) | 59.0 (1.000 ± 0.000) | 25.4 (1.000 ± 0.000) |
| unquantized, no cluster limit, size-blind | 26.7 (1.006 ± 0.003) | 13.2 (1.036 ± 0.013) | 40.8 (1.017 ± 0.004) | 18.4 (1.013 ± 0.018) | 60.1 (1.019 ± 0.005) | 26.2 (1.029 ± 0.026) |
| unquantized, no cluster limit, new angle table | 26.6 (1.003 ± 0.001) | 12.7 (0.999 ± 0.004) | 40.1 (0.999 ± 0.002) | 18.1 (0.997 ± 0.009) | 58.7 (0.995 ± 0.004) | 25.1 (0.986 ± 0.017) |
| network, float | 27.1 (1.023 ± 0.004) | 13.5 (1.065 ± 0.016) | 41.0 (1.024 ± 0.004) | 18.6 (1.027 ± 0.022) | 60.4 (1.024 ± 0.007) | 26.0 (1.024 ± 0.031) |
| 4/4/4/4, sub-area | 67.2 (2.537 ± 0.018) | 48.8 (3.838 ± 0.093) | 82.9 (2.068 ± 0.020) | 61.7 (3.406 ± 0.136) | 108.9 (1.847 ± 0.021) | 89.2 (3.507 ± 0.169) |
| 4/4/4/4, whole sensor | 167.0 (6.302 ± 0.050) | 131.0 (10.303 ± 0.282) | 191.8 (4.785 ± 0.047) | 153.7 (8.482 ± 0.296) | 227.3 (3.855 ± 0.048) | 187.9 (7.384 ± 0.352) |
| bending-angle only 6/6/0/4, sub-area | 35.0 (1.322 ± 0.009) | 23.7 (1.860 ± 0.037) | 48.6 (1.212 ± 0.009) | 30.5 (1.681 ± 0.054) | 68.1 (1.154 ± 0.011) | 38.6 (1.519 ± 0.054) |
| bending-angle only 6/6/0/4, whole sensor | 67.6 (2.550 ± 0.018) | 49.0 (3.856 ± 0.095) | 83.3 (2.078 ± 0.019) | 62.3 (3.436 ± 0.139) | 110.4 (1.873 ± 0.021) | 87.0 (3.418 ± 0.170) |
| bending-angle only, float (F/F/0/F) | 27.2 (1.027 ± 0.004) | 13.5 (1.059 ± 0.016) | 41.2 (1.029 ± 0.004) | 18.4 (1.015 ± 0.021) | 60.7 (1.029 ± 0.007) | 26.0 (1.024 ± 0.029) |

| z0 [µm] | |eta| 0-1.1, pT 2-5 GeV | |eta| 0-1.1, pT >= 5 GeV | |eta| 1.1-1.8, pT 2-5 GeV | |eta| 1.1-1.8, pT >= 5 GeV | |eta| 1.8-2.4, pT 2-5 GeV | |eta| 1.8-2.4, pT >= 5 GeV |
|---|---|---|---|---|---|---|
| unquantized, no cluster limit | 44.6 (1.000 ± 0.000) | 29.4 (1.000 ± 0.000) | 98.1 (1.000 ± 0.000) | 43.5 (1.000 ± 0.000) | 258.9 (1.000 ± 0.000) | 110.8 (1.000 ± 0.000) |
| unquantized, no cluster limit, size-blind | 44.9 (1.006 ± 0.002) | 29.4 (0.999 ± 0.009) | 99.1 (1.011 ± 0.003) | 43.2 (0.994 ± 0.018) | 260.7 (1.007 ± 0.004) | 114.0 (1.029 ± 0.021) |
| unquantized, no cluster limit, new angle table | 44.9 (1.006 ± 0.002) | 29.5 (1.004 ± 0.005) | 97.9 (0.998 ± 0.002) | 42.5 (0.977 ± 0.013) | 257.5 (0.994 ± 0.005) | 113.4 (1.023 ± 0.027) |
| network, float | 45.4 (1.017 ± 0.003) | 30.0 (1.022 ± 0.012) | 100.3 (1.022 ± 0.004) | 44.4 (1.022 ± 0.026) | 262.9 (1.015 ± 0.007) | 117.2 (1.057 ± 0.034) |
| 4/4/4/4, sub-area | 79.3 (1.778 ± 0.012) | 66.1 (2.249 ± 0.063) | 132.4 (1.350 ± 0.013) | 83.4 (1.919 ± 0.073) | 306.2 (1.183 ± 0.013) | 172.0 (1.552 ± 0.083) |
| 4/4/4/4, whole sensor | 184.0 (4.127 ± 0.030) | 163.1 (5.548 ± 0.147) | 277.1 (2.825 ± 0.031) | 202.9 (4.668 ± 0.206) | 502.7 (1.941 ± 0.024) | 342.3 (3.089 ± 0.199) |
| bending-angle only 6/6/0/4, sub-area | 49.0 (1.099 ± 0.006) | 34.1 (1.161 ± 0.023) | 103.0 (1.050 ± 0.007) | 50.3 (1.158 ± 0.038) | 266.5 (1.029 ± 0.008) | 118.0 (1.065 ± 0.046) |
| bending-angle only 6/6/0/4, whole sensor | 79.7 (1.787 ± 0.012) | 66.3 (2.253 ± 0.063) | 133.8 (1.364 ± 0.013) | 83.3 (1.917 ± 0.071) | 311.3 (1.202 ± 0.013) | 171.5 (1.547 ± 0.084) |
| bending-angle only, float (F/F/0/F) | 45.6 (1.023 ± 0.003) | 30.0 (1.020 ± 0.012) | 100.7 (1.027 ± 0.005) | 44.4 (1.021 ± 0.023) | 263.7 (1.019 ± 0.007) | 117.1 (1.057 ± 0.033) |

Flags:

- AAAI: unquantized, no cluster limit: d0 pull RMS 1.17 outside 1 ± 0.15
- AAAI: unquantized, no cluster limit: z0 pull RMS 1.21 outside 1 ± 0.15
- AAAI: unquantized, no cluster limit, size-blind: d0 pull RMS 1.22 outside 1 ± 0.15
- AAAI: unquantized, no cluster limit, size-blind: z0 pull RMS 1.22 outside 1 ± 0.15
- AAAI: unquantized, no cluster limit, new angle table: d0 pull RMS 1.17 outside 1 ± 0.15
- AAAI: unquantized, no cluster limit, new angle table: z0 pull RMS 1.21 outside 1 ± 0.15
- AAAI: network, float: d0 pull RMS 1.22 outside 1 ± 0.15
- AAAI: network, float: z0 pull RMS 1.22 outside 1 ± 0.15
- AAAI: 4/4/4/4, sub-area: z0 pull RMS 1.16 outside 1 ± 0.15
- AAAI: 4/4/4/4, whole sensor: d0 pull RMS 1.17 outside 1 ± 0.15
- AAAI: 4/4/4/4, whole sensor: z0 pull RMS 1.16 outside 1 ± 0.15
- AAAI: bending-angle only 6/6/0/4, sub-area: d0 pull RMS 1.19 outside 1 ± 0.15
- AAAI: bending-angle only 6/6/0/4, sub-area: z0 pull RMS 1.21 outside 1 ± 0.15
- AAAI: bending-angle only 6/6/0/4, whole sensor: z0 pull RMS 1.17 outside 1 ± 0.15
- AAAI: bending-angle only, float (F/F/0/F): d0 pull RMS 1.22 outside 1 ± 0.15
- AAAI: bending-angle only, float (F/F/0/F): z0 pull RMS 1.23 outside 1 ± 0.15

#### IAAA: fixed points, prompt tracks (n = 73,135 of 84,148 in the population; 500 events)

Widths: 68 % of |delivered − true| about zero, µm, ± bootstrap sd. Ratios with 68 % paired bootstrap bands. x = along the 50 µm pitch (z in the barrel, drives z0); y = along the 12.5 µm pitch (r-φ, drives d0); β = bending angle.

| quantization scenario | x/y/α/β bits | d0 [µm] | z0 [µm] | d0 ÷ unquantized, no cluster limit | z0 ÷ unquantized, no cluster limit | d0 ÷ network, float | z0 ÷ network, float | refit fraction |
|---|---|---|---|---|---|---|---|---|
| unquantized, no cluster limit | F/F/F/F | 81.0 ± 0.5 | 183.1 ± 1.5 | 1.000 [1.000, 1.000] | 1.000 [1.000, 1.000] | 0.992 [0.990, 0.995] | 1.000 [0.996, 1.004] | 0.9967 |
| unquantized, no cluster limit, size-blind | F/F/F/F | 81.6 ± 0.5 | 184.0 ± 1.5 | 1.007 [1.005, 1.008] | 1.005 [1.002, 1.006] | 0.999 [0.997, 1.001] | 1.004 [1.001, 1.008] | 0.9967 |
| unquantized, no cluster limit, new angle table | F/F/F/F | 81.5 ± 0.5 | 183.9 ± 1.5 | 1.006 [1.004, 1.008] | 1.004 [1.002, 1.006] | 0.998 [0.995, 1.001] | 1.004 [1.001, 1.008] | 0.9967 |
| network, float | F/F/F/F | 81.7 ± 0.4 | 183.2 ± 1.6 | 1.008 [1.005, 1.010] | 1.000 [0.996, 1.004] | 1.000 [1.000, 1.000] | 1.000 [1.000, 1.000] | 0.9966 |
| 4/4/4/4, sub-area | 4/4/4/4 | 128.7 ± 0.6 | 227.6 ± 1.5 | 1.588 [1.580, 1.596] | 1.243 [1.236, 1.250] | 1.576 [1.567, 1.584] | 1.243 [1.236, 1.251] | 0.9969 |
| 4/4/4/4, whole sensor | 4/4/4/4 | 253.1 ± 1.0 | 399.7 ± 2.6 | 3.122 [3.103, 3.140] | 2.182 [2.165, 2.197] | 3.099 [3.079, 3.117] | 2.182 [2.165, 2.197] | 0.9981 |
| bending-angle only 6/6/0/4, sub-area | 6/6/0/4 | 89.4 ± 0.4 | 187.3 ± 1.6 | 1.103 [1.098, 1.107] | 1.023 [1.018, 1.028] | 1.094 [1.090, 1.099] | 1.023 [1.019, 1.028] | 0.9967 |
| bending-angle only 6/6/0/4, whole sensor | 6/6/0/4 | 129.3 ± 0.6 | 229.4 ± 1.7 | 1.596 [1.587, 1.604] | 1.252 [1.245, 1.261] | 1.584 [1.575, 1.591] | 1.252 [1.245, 1.261] | 0.9969 |
| bending-angle only, float (F/F/0/F) | F/F/0/F | 81.8 ± 0.4 | 184.1 ± 1.5 | 1.009 [1.006, 1.011] | 1.005 [1.002, 1.008] | 1.001 [1.000, 1.002] | 1.005 [1.003, 1.007] | 0.9967 |
| outer tracker only (no refit: the five-parameter track fed into the refit) | – | 587.6 ± 3.8 | 2183.2 ± 12.2 | – | – | – | – | – |

Outer-tracker track alone, same prompt tracks and definitions (corrected 2026-11-17: its d0 is a measurement, the track is a five-parameter fit): prompt share with |d0 − truth| > 100 µm 0.8443 ± 0.0014; d0 pull RMS 1.62, z0 pull RMS 1.32 (within ±5; shares beyond 5: 0.023, 0.019; median σ(d0) 351 µm, σ(z0) 1626 µm); b/c daughters against prompt, area under the curve: by |d0| 0.450 ± 0.006, by |d0|/σ(d0) 0.624 ± 0.006 (true |d0| < 200 µm: 0.364 ± 0.007, 0.550 ± 0.007). d0 residual = track minus particle, the two in the same sign convention (checked on the 1,872 tracks with |true d0| > 3 mm: correlation +0.75, same sign for 93 %).

Why it moved, and honesty of the errors. Precision effect = the quantization scenario's measurements and errors on the clusters "unquantized, no cluster limit" accepted, ÷ "unquantized, no cluster limit". Hit-choice effect = free-running ÷ that (in quantization scenarios with the cap of three clusters per sub-area it includes the cap). Attachment = share of prompt tracks with a crossing cluster on their innermost visited surface that accepted it. Pull RMS within ±5; hit pulls are the innovation pulls of accepted crossing clusters, all surfaces.

| quantization scenario | d0 precision | d0 hit choice | z0 precision | z0 hit choice | correct cluster attached, innermost | same clusters as unquantized, no cluster limit | hit pull RMS y / x / β / α | d0 pull RMS | z0 pull RMS |
|---|---|---|---|---|---|---|---|---|---|
| unquantized, no cluster limit | 1.000 [1.000, 1.000] | 1.000 [1.000, 1.000] | 1.000 [1.000, 1.000] | 1.000 [1.000, 1.000] | 0.9460 ± 0.0010 | 1.000 | 0.92 / 0.96 / 0.98 / 1.00 | 1.11 | 1.19 |
| unquantized, no cluster limit, size-blind | 1.009 [1.007, 1.011] | 0.998 [0.996, 0.998] | 1.003 [1.001, 1.005] | 1.002 [1.000, 1.002] | 0.9451 ± 0.0010 | 0.985 | 0.93 / 0.95 / 0.98 / 1.00 | 1.14 | 1.19 |
| unquantized, no cluster limit, new angle table | 1.000 [1.000, 1.001] | 1.005 [1.004, 1.007] | 1.000 [1.000, 1.000] | 1.004 [1.002, 1.006] | 0.9428 ± 0.0010 | 0.894 | 0.92 / 0.96 / 1.02 / 1.00 | 1.12 | 1.19 |
| network, float | 1.009 [1.007, 1.011] | 0.999 [0.996, 1.001] | 1.003 [1.001, 1.005] | 0.997 [0.994, 1.000] | 0.9436 ± 0.0010 | 0.807 | 0.93 / 0.96 / 1.06 / 0.99 | 1.14 | 1.19 |
| 4/4/4/4, sub-area | 1.588 [1.580, 1.597] | 1.000 [0.997, 1.002] | 1.257 [1.250, 1.265] | 0.989 [0.986, 0.992] | 0.9522 ± 0.0010 | 0.791 | 0.96 / 0.97 / 1.06 / 0.98 | 1.08 | 1.15 |
| 4/4/4/4, whole sensor | 3.054 [3.035, 3.073] | 1.022 [1.020, 1.025] | 2.145 [2.129, 2.159] | 1.017 [1.014, 1.021] | 0.9461 ± 0.0010 | 0.750 | 0.98 / 0.98 / 1.05 / 0.98 | 1.12 | 1.12 |
| bending-angle only 6/6/0/4, sub-area | 1.108 [1.103, 1.111] | 0.996 [0.993, 0.998] | 1.024 [1.021, 1.028] | 0.999 [0.995, 1.002] | 0.9448 ± 0.0010 | 0.804 | 0.94 / 0.96 / 1.05 / not used | 1.12 | 1.18 |
| bending-angle only 6/6/0/4, whole sensor | 1.589 [1.580, 1.597] | 1.004 [1.002, 1.007] | 1.258 [1.250, 1.266] | 0.996 [0.993, 0.999] | 0.9490 ± 0.0010 | 0.790 | 0.95 / 0.96 / 1.05 / not used | 1.09 | 1.15 |
| bending-angle only, float (F/F/0/F) | 1.009 [1.007, 1.011] | 1.000 [0.997, 1.002] | 1.003 [1.001, 1.005] | 1.002 [0.999, 1.005] | 0.9415 ± 0.0010 | 0.811 | 0.93 / 0.95 / 1.06 / not used | 1.14 | 1.19 |

By cell (six prompt cells; counts 31,437, 3,211, 19,682, 1,585, 16,225, 995): width in µm and, in brackets, ratio to "unquantized, no cluster limit".

| d0 [µm] | |eta| 0-1.1, pT 2-5 GeV | |eta| 0-1.1, pT >= 5 GeV | |eta| 1.1-1.8, pT 2-5 GeV | |eta| 1.1-1.8, pT >= 5 GeV | |eta| 1.8-2.4, pT 2-5 GeV | |eta| 1.8-2.4, pT >= 5 GeV |
|---|---|---|---|---|---|---|
| unquantized, no cluster limit | 58.2 (1.000 ± 0.000) | 26.5 (1.000 ± 0.000) | 99.2 (1.000 ± 0.000) | 42.8 (1.000 ± 0.000) | 140.4 (1.000 ± 0.000) | 72.1 (1.000 ± 0.000) |
| unquantized, no cluster limit, size-blind | 58.3 (1.001 ± 0.002) | 25.7 (0.971 ± 0.017) | 99.8 (1.006 ± 0.003) | 42.6 (0.996 ± 0.014) | 141.9 (1.010 ± 0.003) | 73.5 (1.019 ± 0.022) |
| unquantized, no cluster limit, new angle table | 58.4 (1.003 ± 0.001) | 26.5 (1.000 ± 0.005) | 99.6 (1.004 ± 0.003) | 42.9 (1.004 ± 0.010) | 142.3 (1.013 ± 0.004) | 73.2 (1.016 ± 0.023) |
| network, float | 58.3 (1.001 ± 0.003) | 25.9 (0.977 ± 0.018) | 100.5 (1.013 ± 0.005) | 42.2 (0.987 ± 0.019) | 142.3 (1.014 ± 0.006) | 74.2 (1.029 ± 0.036) |
| 4/4/4/4, sub-area | 102.7 (1.763 ± 0.012) | 63.7 (2.406 ± 0.068) | 146.1 (1.472 ± 0.015) | 87.6 (2.049 ± 0.074) | 204.5 (1.456 ± 0.015) | 136.7 (1.896 ± 0.101) |
| 4/4/4/4, whole sensor | 212.2 (3.644 ± 0.026) | 144.3 (5.450 ± 0.165) | 288.0 (2.902 ± 0.030) | 199.4 (4.663 ± 0.186) | 342.9 (2.442 ± 0.029) | 247.5 (3.432 ± 0.185) |
| bending-angle only 6/6/0/4, sub-area | 66.1 (1.134 ± 0.006) | 36.0 (1.360 ± 0.035) | 106.7 (1.076 ± 0.008) | 53.4 (1.249 ± 0.040) | 152.8 (1.088 ± 0.010) | 85.7 (1.188 ± 0.063) |
| bending-angle only 6/6/0/4, whole sensor | 102.9 (1.768 ± 0.012) | 63.7 (2.405 ± 0.068) | 147.3 (1.484 ± 0.015) | 87.6 (2.049 ± 0.073) | 204.9 (1.459 ± 0.015) | 133.5 (1.852 ± 0.098) |
| bending-angle only, float (F/F/0/F) | 58.3 (1.001 ± 0.003) | 25.8 (0.973 ± 0.017) | 101.3 (1.021 ± 0.005) | 42.5 (0.993 ± 0.018) | 142.2 (1.013 ± 0.006) | 73.4 (1.018 ± 0.034) |

| z0 [µm] | |eta| 0-1.1, pT 2-5 GeV | |eta| 0-1.1, pT >= 5 GeV | |eta| 1.1-1.8, pT 2-5 GeV | |eta| 1.1-1.8, pT >= 5 GeV | |eta| 1.8-2.4, pT 2-5 GeV | |eta| 1.8-2.4, pT >= 5 GeV |
|---|---|---|---|---|---|---|
| unquantized, no cluster limit | 80.7 (1.000 ± 0.000) | 42.7 (1.000 ± 0.000) | 236.4 (1.000 ± 0.000) | 102.6 (1.000 ± 0.000) | 579.3 (1.000 ± 0.000) | 281.9 (1.000 ± 0.000) |
| unquantized, no cluster limit, size-blind | 80.9 (1.002 ± 0.002) | 42.8 (1.000 ± 0.009) | 235.9 (0.998 ± 0.002) | 103.3 (1.007 ± 0.014) | 582.4 (1.005 ± 0.004) | 289.2 (1.026 ± 0.017) |
| unquantized, no cluster limit, new angle table | 81.0 (1.003 ± 0.001) | 42.6 (0.998 ± 0.004) | 237.2 (1.003 ± 0.003) | 102.5 (1.000 ± 0.014) | 583.5 (1.007 ± 0.005) | 284.2 (1.008 ± 0.024) |
| network, float | 80.8 (1.001 ± 0.002) | 42.9 (1.004 ± 0.010) | 234.6 (0.992 ± 0.005) | 101.9 (0.994 ± 0.020) | 581.7 (1.004 ± 0.006) | 296.2 (1.051 ± 0.031) |
| 4/4/4/4, sub-area | 119.6 (1.482 ± 0.010) | 91.0 (2.130 ± 0.052) | 274.9 (1.163 ± 0.011) | 154.8 (1.510 ± 0.058) | 757.6 (1.308 ± 0.014) | 417.5 (1.481 ± 0.066) |
| 4/4/4/4, whole sensor | 243.1 (3.013 ± 0.023) | 202.0 (4.727 ± 0.130) | 447.2 (1.892 ± 0.022) | 322.6 (3.146 ± 0.142) | 1225.3 (2.115 ± 0.026) | 800.4 (2.840 ± 0.135) |
| bending-angle only 6/6/0/4, sub-area | 84.4 (1.046 ± 0.005) | 49.0 (1.146 ± 0.023) | 240.9 (1.019 ± 0.007) | 107.2 (1.045 ± 0.026) | 596.7 (1.030 ± 0.007) | 314.5 (1.116 ± 0.036) |
| bending-angle only 6/6/0/4, whole sensor | 119.7 (1.483 ± 0.010) | 91.1 (2.132 ± 0.052) | 278.3 (1.177 ± 0.011) | 156.5 (1.526 ± 0.058) | 764.7 (1.320 ± 0.014) | 427.3 (1.516 ± 0.066) |
| bending-angle only, float (F/F/0/F) | 80.7 (1.001 ± 0.002) | 43.1 (1.007 ± 0.010) | 238.4 (1.008 ± 0.005) | 104.4 (1.018 ± 0.022) | 582.6 (1.006 ± 0.006) | 298.6 (1.059 ± 0.032) |

Flags:

- IAAA: unquantized, no cluster limit: z0 pull RMS 1.19 outside 1 ± 0.15
- IAAA: unquantized, no cluster limit, size-blind: z0 pull RMS 1.19 outside 1 ± 0.15
- IAAA: unquantized, no cluster limit, new angle table: z0 pull RMS 1.19 outside 1 ± 0.15
- IAAA: network, float: z0 pull RMS 1.19 outside 1 ± 0.15
- IAAA: 4/4/4/4, sub-area: z0 pull RMS 1.15 outside 1 ± 0.15
- IAAA: bending-angle only 6/6/0/4, sub-area: z0 pull RMS 1.18 outside 1 ± 0.15
- IAAA: bending-angle only 6/6/0/4, whole sensor: z0 pull RMS 1.15 outside 1 ± 0.15
- IAAA: bending-angle only, float (F/F/0/F): z0 pull RMS 1.19 outside 1 ± 0.15

## 3. Scans, one output at a time

Curves: 68 % half-width with its bootstrap band, 95 % half-width dashed (plotted, not read). Position axes carry the step, the sub-area bits and the whole-sensor bits. Full tables per point: `results/scans_<detector scenario>.md`; numbers: `results/scans.json`.

![scan_y_AAAA](results/ptcap/fig/scan_y_AAAA.png)

![scan_cells_y_AAAA](results/ptcap/fig/scan_cells_y_AAAA.png)

![scan_x_AAAA](results/ptcap/fig/scan_x_AAAA.png)

![scan_cells_x_AAAA](results/ptcap/fig/scan_cells_x_AAAA.png)

![scan_alpha_AAAA](results/ptcap/fig/scan_alpha_AAAA.png)

![scan_cells_alpha_AAAA](results/ptcap/fig/scan_cells_alpha_AAAA.png)

![scan_beta_AAAA](results/ptcap/fig/scan_beta_AAAA.png)

![scan_cells_beta_AAAA](results/ptcap/fig/scan_cells_beta_AAAA.png)

#### AAAA: bits needed to stay within +10 % of the float reference (today's position base, measured)

Reference: "network, float" for the down-scans (others float); "bending-angle only, float" for the bending-angle-only family; for the up-scans from 4/4/4/4 (others at 4 bits) the same output unquantized with the other three at 4 bits where the scan has that end point (the rerun with the pT-ranked cap), otherwise the finest scanned value (the first scan). Rule: 68 % width only; in each replica the ratio curve is replaced by its running maximum from the finest value; the smallest passing bit count; quoted = 90 % quantile over replicas (median in brackets). Position bits are sub-area bits (whole sensor = +2). The design number holds for all its cells at once. The six-cell design number includes the cell |η| 1.8-2.4, pT ≥ 5 GeV with 995 tracks (5 below the 1,000 rule: minor deviation); the four-cell one pools the two forward |η| ranges as the plan's pooling order says.

| output (quantity read) | prompt, all | design number, six prompt cells | design number, forward |η| ranges pooled (four cells) | |eta| 0-1.1, pT 2-5 GeV | |eta| 0-1.1, pT >= 5 GeV | |eta| 1.1-1.8, pT 2-5 GeV | |eta| 1.1-1.8, pT >= 5 GeV | |eta| 1.8-2.4, pT 2-5 GeV | |eta| 1.8-2.4, pT >= 5 GeV | b/c daughters, pT 2-5 GeV | b/c daughters, pT >= 5 GeV | displaced inside IL1, pT 2-5 GeV | displaced inside IL1, pT >= 5 GeV | |eta| 1.1-2.4, pT 2-5 GeV | |eta| 1.1-2.4, pT >= 5 GeV |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| y (d0) | 7 (median 7) | 9 (median 8) | 8 (median 8) | 8 (median 7) | 8 (median 8) | 7 (median 7) | 9 (median 8) | 7 (median 7) | 8 (median 7) | 8 (median 7) | 8 (median 8) | 7 (median 7) | not read: fewer than 1,000 tracks | 7 (median 7) | 8 (median 8) |
| up from 4/4/4/4: y (d0) | 7 (median 7) | 9 (median 8) | 8 (median 8) | 8 (median 7) | 8 (median 8) | 7 (median 7) | 8 (median 8) | 7 (median 7) | 8 (median 8) | 8 (median 7) | 9 (median 8) | 7 (median 7) | not read: fewer than 1,000 tracks | 7 (median 7) | 8 (median 8) |
| x (z0) | 6 (median 6) | 7 (median 7) | 7 (median 7) | 6 (median 6) | 7 (median 7) | 6 (median 5) | 7 (median 7) | 5 (median 5) | 7 (median 5) | 7 (median 6) | 7 (median 6) | 6 (median 6) | not read: fewer than 1,000 tracks | 5 (median 5) | 7 (median 6) |
| up from 4/4/4/4: x (z0) | 6 (median 6) | 7 (median 7) | 7 (median 6) | 6 (median 6) | 7 (median 6) | 6 (median 5) | 6 (median 6) | 5 (median 5) | 6 (median 5) | 6 (median 6) | 7 (median 6) | 6 (median 6) | not read: fewer than 1,000 tracks | 5 (median 5) | 6 (median 6) |
| alpha (z0) | not sent passes | not sent (median not sent) | not sent (median not sent) | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not read: fewer than 1,000 tracks | not sent passes | not sent passes |
| up from 4/4/4/4: alpha (z0) | not sent passes | not sent (median not sent) | not sent (median not sent) | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not read: fewer than 1,000 tracks | not sent passes | not sent passes |
| beta (d0) | not sent passes | not sent (median not sent) | not sent (median not sent) | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not read: fewer than 1,000 tracks | not sent passes | not sent passes |
| up from 4/4/4/4: beta (d0) | not sent passes | not sent (median not sent) | not sent (median not sent) | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not read: fewer than 1,000 tracks | not sent passes | not sent passes |
| bending-angle-only family, beta (d0) (d0) | more than 7 bits (ratio at 7 bits 1.217, upper 90 % bound 1.223) | more than 7 (median more than 7) | more than 7 (median more than 7) | more than 7 bits (ratio at 7 bits 1.285, upper 90 % bound 1.296) | more than 7 bits (ratio at 7 bits 1.701, upper 90 % bound 1.758) | more than 7 bits (ratio at 7 bits 1.179, upper 90 % bound 1.192) | more than 7 bits (ratio at 7 bits 1.658, upper 90 % bound 1.714) | more than 7 bits (ratio at 7 bits 1.119, upper 90 % bound 1.133) | more than 7 bits (ratio at 7 bits 1.410, upper 90 % bound 1.494) | more than 7 bits (ratio at 7 bits 1.317, upper 90 % bound 1.357) | more than 7 bits (ratio at 7 bits 1.589, upper 90 % bound 1.654) | more than 7 bits (ratio at 7 bits 1.193, upper 90 % bound 1.222) | not read: fewer than 1,000 tracks | more than 7 bits (ratio at 7 bits 1.147, upper 90 % bound 1.156) | more than 7 bits (ratio at 7 bits 1.572, upper 90 % bound 1.623) |
| bending-angle-only family, x = y (d0) (d0) | 7 (median 7) | more than 8 (median 8) | 8 (median 8) | 8 (median 7) | 8 (median 8) | 7 (median 7) | more than 8 bits (ratio at 8 bits 1.073, upper 90 % bound 1.109) | 7 (median 7) | 8 (median 7) | 8 (median 7) | 8 (median 8) | 7 (median 7) | not read: fewer than 1,000 tracks | 7 (median 7) | 8 (median 8) |
| bending-angle-only family, x = y (z0) (z0) | 6 (median 6) | 7 (median 7) | 7 (median 7) | 6 (median 6) | 7 (median 7) | 6 (median 5) | 7 (median 7) | 5 (median 5) | 6 (median 6) | 7 (median 6) | 7 (median 7) | 6 (median 6) | not read: fewer than 1,000 tracks | 5 (median 5) | 7 (median 6) |

Non-monotonic steps (a finer value worse than the next coarser one by more than 2 paired sd; reported, not smoothed):

- beta, displaced inside IL1, pT 2-5 GeV: 4 bits worse than 3 by 0.014 (2.1 sd)
- up from 4/4/4/4: beta, displaced inside IL1, pT 2-5 GeV: 4 bits worse than 3 by 0.017 (2.7 sd)
- up from 4/4/4/4: beta, prompt, |eta| 1.1-2.4, pT 2-5 GeV: 5 bits worse than 4 by 0.003 (2.4 sd)


![scan_y_AAAI](results/ptcap/fig/scan_y_AAAI.png)

![scan_cells_y_AAAI](results/ptcap/fig/scan_cells_y_AAAI.png)

![scan_x_AAAI](results/ptcap/fig/scan_x_AAAI.png)

![scan_cells_x_AAAI](results/ptcap/fig/scan_cells_x_AAAI.png)

![scan_alpha_AAAI](results/ptcap/fig/scan_alpha_AAAI.png)

![scan_cells_alpha_AAAI](results/ptcap/fig/scan_cells_alpha_AAAI.png)

![scan_beta_AAAI](results/ptcap/fig/scan_beta_AAAI.png)

![scan_cells_beta_AAAI](results/ptcap/fig/scan_cells_beta_AAAI.png)

#### AAAI: bits needed to stay within +10 % of the float reference (today's position base, measured)

Reference: "network, float" for the down-scans (others float); "bending-angle only, float" for the bending-angle-only family; for the up-scans from 4/4/4/4 (others at 4 bits) the same output unquantized with the other three at 4 bits where the scan has that end point (the rerun with the pT-ranked cap), otherwise the finest scanned value (the first scan). Rule: 68 % width only; in each replica the ratio curve is replaced by its running maximum from the finest value; the smallest passing bit count; quoted = 90 % quantile over replicas (median in brackets). Position bits are sub-area bits (whole sensor = +2). The design number holds for all its cells at once. The six-cell design number includes the cell |η| 1.8-2.4, pT ≥ 5 GeV with 995 tracks (5 below the 1,000 rule: minor deviation); the four-cell one pools the two forward |η| ranges as the plan's pooling order says.

| output (quantity read) | prompt, all | design number, six prompt cells | design number, forward |η| ranges pooled (four cells) | |eta| 0-1.1, pT 2-5 GeV | |eta| 0-1.1, pT >= 5 GeV | |eta| 1.1-1.8, pT 2-5 GeV | |eta| 1.1-1.8, pT >= 5 GeV | |eta| 1.8-2.4, pT 2-5 GeV | |eta| 1.8-2.4, pT >= 5 GeV | b/c daughters, pT 2-5 GeV | b/c daughters, pT >= 5 GeV | displaced inside IL1, pT 2-5 GeV | displaced inside IL1, pT >= 5 GeV | |eta| 1.1-2.4, pT 2-5 GeV | |eta| 1.1-2.4, pT >= 5 GeV |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| y (d0) | 7 (median 7) | 9 (median 8) | 8 (median 8) | 7 (median 7) | 8 (median 8) | 7 (median 7) | 9 (median 8) | 7 (median 7) | 8 (median 8) | 8 (median 7) | 8 (median 8) | 7 (median 7) | not read: fewer than 1,000 tracks | 7 (median 7) | 8 (median 8) |
| up from 4/4/4/4: y (d0) | 7 (median 7) | 9 (median 8) | 8 (median 8) | 7 (median 7) | 8 (median 8) | 7 (median 7) | 9 (median 8) | 7 (median 7) | 8 (median 8) | 8 (median 8) | 8 (median 8) | 7 (median 7) | not read: fewer than 1,000 tracks | 7 (median 7) | 8 (median 8) |
| x (z0) | 6 (median 6) | 7 (median 7) | 7 (median 7) | 6 (median 6) | 7 (median 7) | 6 (median 6) | 7 (median 7) | 5 (median 5) | 7 (median 6) | 7 (median 6) | 7 (median 6) | 6 (median 6) | not read: fewer than 1,000 tracks | 5 (median 5) | 7 (median 6) |
| up from 4/4/4/4: x (z0) | 6 (median 6) | 7 (median 7) | 7 (median 7) | 6 (median 6) | 7 (median 7) | 6 (median 5) | 6 (median 6) | 5 (median 5) | 6 (median 6) | 7 (median 6) | 7 (median 7) | 6 (median 6) | not read: fewer than 1,000 tracks | 5 (median 5) | 6 (median 6) |
| alpha (z0) | not sent passes | not sent (median not sent) | not sent (median not sent) | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not read: fewer than 1,000 tracks | not sent passes | not sent passes |
| up from 4/4/4/4: alpha (z0) | not sent passes | not sent (median not sent) | not sent (median not sent) | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not read: fewer than 1,000 tracks | not sent passes | not sent passes |
| beta (d0) | not sent passes | not sent (median not sent) | not sent (median not sent) | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not read: fewer than 1,000 tracks | not sent passes | not sent passes |
| up from 4/4/4/4: beta (d0) | not sent passes | not sent (median not sent) | not sent (median not sent) | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not read: fewer than 1,000 tracks | not sent passes | not sent passes |
| bending-angle-only family, beta (d0) (d0) | more than 7 bits (ratio at 7 bits 1.223, upper 90 % bound 1.230) | more than 7 (median more than 7) | more than 7 (median more than 7) | more than 7 bits (ratio at 7 bits 1.289, upper 90 % bound 1.302) | more than 7 bits (ratio at 7 bits 1.763, upper 90 % bound 1.801) | more than 7 bits (ratio at 7 bits 1.179, upper 90 % bound 1.190) | more than 7 bits (ratio at 7 bits 1.666, upper 90 % bound 1.727) | more than 7 bits (ratio at 7 bits 1.116, upper 90 % bound 1.129) | more than 7 bits (ratio at 7 bits 1.470, upper 90 % bound 1.555) | more than 7 bits (ratio at 7 bits 1.313, upper 90 % bound 1.351) | more than 7 bits (ratio at 7 bits 1.581, upper 90 % bound 1.659) | more than 7 bits (ratio at 7 bits 1.192, upper 90 % bound 1.228) | not read: fewer than 1,000 tracks | more than 7 bits (ratio at 7 bits 1.146, upper 90 % bound 1.156) | more than 7 bits (ratio at 7 bits 1.613, upper 90 % bound 1.659) |
| bending-angle-only family, x = y (d0) (d0) | 7 (median 7) | more than 8 (median 8) | 8 (median 8) | 7 (median 7) | 8 (median 8) | 7 (median 7) | more than 8 bits (ratio at 8 bits 1.077, upper 90 % bound 1.111) | 7 (median 7) | 8 (median 8) | 8 (median 7) | 8 (median 8) | 7 (median 7) | not read: fewer than 1,000 tracks | 7 (median 7) | 8 (median 8) |
| bending-angle-only family, x = y (z0) (z0) | 6 (median 6) | 7 (median 7) | 7 (median 7) | 6 (median 6) | 7 (median 7) | 6 (median 5) | 7 (median 7) | 5 (median 5) | 6 (median 6) | 7 (median 6) | 7 (median 7) | 6 (median 6) | not read: fewer than 1,000 tracks | 5 (median 5) | 7 (median 6) |

Non-monotonic steps (a finer value worse than the next coarser one by more than 2 paired sd; reported, not smoothed):

- alpha, prompt, |eta| 1.8-2.4, pT >= 5 GeV: 6 bits worse than 5 by 0.019 (2.1 sd)


![scan_y_IAAA](results/ptcap/fig/scan_y_IAAA.png)

![scan_cells_y_IAAA](results/ptcap/fig/scan_cells_y_IAAA.png)

![scan_x_IAAA](results/ptcap/fig/scan_x_IAAA.png)

![scan_cells_x_IAAA](results/ptcap/fig/scan_cells_x_IAAA.png)

![scan_alpha_IAAA](results/ptcap/fig/scan_alpha_IAAA.png)

![scan_cells_alpha_IAAA](results/ptcap/fig/scan_cells_alpha_IAAA.png)

![scan_beta_IAAA](results/ptcap/fig/scan_beta_IAAA.png)

![scan_cells_beta_IAAA](results/ptcap/fig/scan_cells_beta_IAAA.png)

#### IAAA: bits needed to stay within +10 % of the float reference (today's position base, measured)

Reference: "network, float" for the down-scans (others float); "bending-angle only, float" for the bending-angle-only family; for the up-scans from 4/4/4/4 (others at 4 bits) the same output unquantized with the other three at 4 bits where the scan has that end point (the rerun with the pT-ranked cap), otherwise the finest scanned value (the first scan). Rule: 68 % width only; in each replica the ratio curve is replaced by its running maximum from the finest value; the smallest passing bit count; quoted = 90 % quantile over replicas (median in brackets). Position bits are sub-area bits (whole sensor = +2). The design number holds for all its cells at once. The six-cell design number includes the cell |η| 1.8-2.4, pT ≥ 5 GeV with 995 tracks (5 below the 1,000 rule: minor deviation); the four-cell one pools the two forward |η| ranges as the plan's pooling order says.

| output (quantity read) | prompt, all | design number, six prompt cells | design number, forward |η| ranges pooled (four cells) | |eta| 0-1.1, pT 2-5 GeV | |eta| 0-1.1, pT >= 5 GeV | |eta| 1.1-1.8, pT 2-5 GeV | |eta| 1.1-1.8, pT >= 5 GeV | |eta| 1.8-2.4, pT 2-5 GeV | |eta| 1.8-2.4, pT >= 5 GeV | b/c daughters, pT 2-5 GeV | b/c daughters, pT >= 5 GeV | displaced inside IL1, pT 2-5 GeV | displaced inside IL1, pT >= 5 GeV | |eta| 1.1-2.4, pT 2-5 GeV | |eta| 1.1-2.4, pT >= 5 GeV |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| y (d0) | 6 (median 6) | 8 (median 8) | 8 (median 8) | 7 (median 7) | 8 (median 8) | 6 (median 6) | 8 (median 8) | 6 (median 6) | 8 (median 8) | 6 (median 6) | 8 (median 8) | 7 (median 6) | not read: fewer than 1,000 tracks | 6 (median 6) | 8 (median 8) |
| up from 4/4/4/4: y (d0) | 6 (median 6) | 8 (median 8) | 8 (median 8) | 7 (median 7) | 8 (median 8) | 6 (median 6) | 8 (median 7) | 6 (median 6) | 8 (median 7) | 7 (median 6) | 8 (median 8) | 7 (median 6) | not read: fewer than 1,000 tracks | 6 (median 6) | 8 (median 8) |
| x (z0) | 5 (median 5) | 7 (median 7) | 7 (median 7) | 6 (median 6) | 7 (median 7) | 5 (median 5) | 6 (median 6) | 6 (median 6) | 6 (median 6) | 6 (median 6) | 7 (median 6) | 6 (median 6) | not read: fewer than 1,000 tracks | 5 (median 5) | 6 (median 6) |
| up from 4/4/4/4: x (z0) | 5 (median 5) | 7 (median 7) | 7 (median 7) | 6 (median 6) | 7 (median 7) | 5 (median 5) | 6 (median 6) | 6 (median 6) | 7 (median 6) | 7 (median 6) | 7 (median 7) | 6 (median 6) | not read: fewer than 1,000 tracks | 6 (median 5) | 6 (median 6) |
| alpha (z0) | not sent passes | not sent (median not sent) | not sent (median not sent) | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not read: fewer than 1,000 tracks | not sent passes | not sent passes |
| up from 4/4/4/4: alpha (z0) | not sent passes | not sent (median not sent) | not sent (median not sent) | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not read: fewer than 1,000 tracks | not sent passes | not sent passes |
| beta (d0) | not sent passes | not sent (median not sent) | not sent (median not sent) | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not read: fewer than 1,000 tracks | not sent passes | not sent passes |
| up from 4/4/4/4: beta (d0) | not sent passes | not sent (median not sent) | not sent (median not sent) | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not read: fewer than 1,000 tracks | not sent passes | not sent passes |
| bending-angle-only family, beta (d0) (d0) | 4 (median 2) | more than 7 (median more than 7) | more than 7 (median more than 7) | more than 7 bits (ratio at 7 bits 1.134, upper 90 % bound 1.141) | more than 7 bits (ratio at 7 bits 1.399, upper 90 % bound 1.445) | 2 or fewer | more than 7 bits (ratio at 7 bits 1.255, upper 90 % bound 1.303) | 2 or fewer | more than 7 bits (ratio at 7 bits 1.156, upper 90 % bound 1.220) | 2 or fewer | more than 7 bits (ratio at 7 bits 1.368, upper 90 % bound 1.420) | more than 7 bits (ratio at 7 bits 1.084, upper 90 % bound 1.107) | not read: fewer than 1,000 tracks | 2 or fewer | more than 7 bits (ratio at 7 bits 1.214, upper 90 % bound 1.255) |
| bending-angle-only family, x = y (d0) (d0) | 6 (median 6) | 8 (median 8) | 8 (median 8) | 7 (median 7) | 8 (median 8) | 6 (median 6) | 8 (median 8) | 6 (median 6) | 8 (median 7) | 6 (median 6) | 8 (median 8) | 6 (median 6) | not read: fewer than 1,000 tracks | 6 (median 6) | 8 (median 8) |
| bending-angle-only family, x = y (z0) (z0) | 5 (median 5) | 7 (median 7) | 7 (median 7) | 6 (median 6) | 7 (median 7) | 5 (median 5) | 6 (median 6) | 6 (median 6) | 7 (median 6) | 7 (median 6) | 7 (median 6) | 6 (median 6) | not read: fewer than 1,000 tracks | 6 (median 5) | 6 (median 6) |

Non-monotonic steps (a finer value worse than the next coarser one by more than 2 paired sd; reported, not smoothed):

- alpha, b/c daughters, pT >= 5 GeV: 5 bits worse than 4 by 0.009 (2.1 sd)
- alpha, prompt, |eta| 1.1-2.4, pT 2-5 GeV: 5 bits worse than 4 by 0.004 (2.2 sd)
- up from 4/4/4/4: beta, prompt, |eta| 1.1-1.8, pT >= 5 GeV: 4 bits worse than 3 by 0.015 (2.1 sd)
- up from 4/4/4/4: beta, displaced inside IL1, pT 2-5 GeV: 5 bits worse than 4 by 0.012 (2.2 sd)
- up from 4/4/4/4: beta, prompt, |eta| 1.1-2.4, pT >= 5 GeV: 4 bits worse than 3 by 0.017 (2.1 sd)
- bending-angle-only family, beta (d0), prompt, |eta| 0-1.1, pT 2-5 GeV: 6 bits worse than 5 by 0.002 (2.0 sd)
- bending-angle-only family, beta (d0), prompt, |eta| 0-1.1, pT >= 5 GeV: 6 bits worse than 5 by 0.007 (2.1 sd)


## 4. Allocations with 16 bits, and the bending-angle-only family

#### AAAA: allocations with 16 bits in total (sub-area), per-link angle ranges, and their one-global-range twins

| quantization scenario | d0 [µm] | z0 [µm] | d0 ÷ unquantized, no cluster limit | z0 ÷ unquantized, no cluster limit | d0 ÷ network, float | z0 ÷ network, float | share of replicas best among the listed per-link allocations, d0 / z0 |
|---|---|---|---|---|---|---|---|
| 4/4/4/4, sub-area | 76.6 ± 0.3 | 116.5 ± 0.7 | 2.212 [2.200, 2.224] | 1.417 [1.408, 1.427] | 2.160 [2.150, 2.172] | 1.394 [1.383, 1.404] | 0.00 / 0.00 |
| 5/5/3/3 (x 75 µm, y 75 µm) | 54.7 ± 0.2 | 94.3 ± 0.7 | 1.582 [1.573, 1.590] | 1.146 [1.140, 1.153] | 1.544 [1.537, 1.552] | 1.127 [1.120, 1.134] | 0.00 / 0.00 |
| 6/6/2/2 (x 37.5 µm, y 37.5 µm) | 43.2 ± 0.2 | 86.9 ± 0.6 | 1.247 [1.242, 1.253] | 1.057 [1.052, 1.063] | 1.218 [1.213, 1.224] | 1.039 [1.034, 1.045] | 0.00 / 0.00 |
| 5/6/2/3 (x 75 µm, y 37.5 µm) | 43.0 ± 0.2 | 94.0 ± 0.6 | 1.242 [1.236, 1.247] | 1.143 [1.137, 1.149] | 1.212 [1.208, 1.218] | 1.124 [1.117, 1.130] | 0.00 / 0.00 |
| 4/6/3/3 (x 150 µm, y 37.5 µm) | 42.8 ± 0.2 | 116.2 ± 0.6 | 1.236 [1.231, 1.242] | 1.413 [1.405, 1.423] | 1.207 [1.202, 1.213] | 1.390 [1.380, 1.400] | 0.00 / 0.00 |
| 4/7/2/3 (x 150 µm, y 18.75 µm) | 37.1 ± 0.2 | 115.8 ± 0.6 | 1.073 [1.069, 1.077] | 1.408 [1.400, 1.418] | 1.048 [1.045, 1.052] | 1.385 [1.375, 1.395] | 0.00 / 0.00 |
| 5/7/2/2 (x 75 µm, y 18.75 µm) | 37.4 ± 0.2 | 94.5 ± 0.6 | 1.081 [1.077, 1.085] | 1.149 [1.143, 1.156] | 1.056 [1.052, 1.059] | 1.130 [1.123, 1.137] | 0.00 / 0.00 |
| 6/7/0/3 (x 37.5 µm, y 18.75 µm) | 37.5 ± 0.2 | 87.0 ± 0.6 | 1.084 [1.080, 1.088] | 1.058 [1.053, 1.063] | 1.058 [1.056, 1.063] | 1.041 [1.036, 1.045] | 0.00 / 0.00 |
| bending-angle only 6/6/0/4, sub-area | 43.2 ± 0.2 | 86.7 ± 0.7 | 1.248 [1.242, 1.253] | 1.054 [1.049, 1.060] | 1.218 [1.214, 1.224] | 1.036 [1.031, 1.042] | 0.00 / 0.00 |
| 7/7/0/2 (x 18.75 µm, y 18.75 µm) | 37.7 ± 0.2 | 85.2 ± 0.7 | 1.090 [1.085, 1.093] | 1.037 [1.032, 1.040] | 1.064 [1.060, 1.068] | 1.020 [1.015, 1.023] | 0.00 / 0.08 |
| 8/8/0/0 (x 9.375 µm, y 9.375 µm) | 36.4 ± 0.2 | 84.7 ± 0.7 | 1.051 [1.047, 1.054] | 1.031 [1.027, 1.034] | 1.026 [1.023, 1.029] | 1.014 [1.010, 1.017] | 1.00 / 0.92 |
| 4/4/4/4 (x 150 µm, y 150 µm), one global angle range | 76.7 ± 0.3 | 116.3 ± 0.7 | 2.217 [2.205, 2.229] | 1.414 [1.406, 1.425] | 2.164 [2.154, 2.176] | 1.391 [1.381, 1.402] | – |
| 5/5/3/3 (x 75 µm, y 75 µm), one global angle range | 54.8 ± 0.2 | 94.4 ± 0.7 | 1.585 [1.577, 1.593] | 1.148 [1.141, 1.155] | 1.547 [1.540, 1.555] | 1.129 [1.122, 1.136] | – |
| 6/6/2/2 (x 37.5 µm, y 37.5 µm), one global angle range | 43.3 ± 0.2 | 87.1 ± 0.7 | 1.250 [1.244, 1.255] | 1.060 [1.054, 1.065] | 1.221 [1.216, 1.226] | 1.042 [1.037, 1.047] | – |
| 5/6/2/3 (x 75 µm, y 37.5 µm), one global angle range | 43.1 ± 0.2 | 94.4 ± 0.6 | 1.246 [1.240, 1.251] | 1.148 [1.142, 1.154] | 1.216 [1.211, 1.222] | 1.129 [1.122, 1.135] | – |
| 4/6/3/3 (x 150 µm, y 37.5 µm), one global angle range | 42.8 ± 0.2 | 116.2 ± 0.6 | 1.238 [1.232, 1.243] | 1.414 [1.404, 1.423] | 1.209 [1.204, 1.214] | 1.390 [1.380, 1.399] | – |
| 4/7/2/3 (x 150 µm, y 18.75 µm), one global angle range | 37.2 ± 0.2 | 116.1 ± 0.6 | 1.075 [1.071, 1.079] | 1.412 [1.404, 1.423] | 1.050 [1.046, 1.054] | 1.389 [1.379, 1.399] | – |
| 5/7/2/2 (x 75 µm, y 18.75 µm), one global angle range | 37.5 ± 0.2 | 94.7 ± 0.6 | 1.083 [1.079, 1.087] | 1.152 [1.146, 1.158] | 1.058 [1.054, 1.062] | 1.133 [1.126, 1.140] | – |
| 6/7/0/3 (x 37.5 µm, y 18.75 µm), one global angle range | 37.6 ± 0.2 | 87.3 ± 0.6 | 1.086 [1.082, 1.089] | 1.061 [1.056, 1.066] | 1.060 [1.057, 1.064] | 1.044 [1.038, 1.048] | – |
| 6/6/0/4 (x 37.5 µm, y 37.5 µm), one global angle range | 43.2 ± 0.2 | 86.7 ± 0.6 | 1.247 [1.241, 1.252] | 1.055 [1.049, 1.060] | 1.217 [1.212, 1.223] | 1.037 [1.032, 1.042] | – |
| 7/7/0/2 (x 18.75 µm, y 18.75 µm), one global angle range | 37.7 ± 0.2 | 85.2 ± 0.7 | 1.090 [1.086, 1.094] | 1.036 [1.031, 1.039] | 1.064 [1.061, 1.068] | 1.019 [1.014, 1.022] | – |

#### AAAA: bending-angle-only family (comparison only: whether a one-angle refit is implementable is doubtful)

| quantization scenario | d0 [µm] | z0 [µm] | d0 ÷ unquantized, no cluster limit | z0 ÷ unquantized, no cluster limit | d0 ÷ bending-angle only, float (F/F/0/F) | z0 ÷ bending-angle only, float (F/F/0/F) |
|---|---|---|---|---|---|---|
| bending-angle only, float (F/F/0/F) | 35.5 ± 0.2 | 84.1 ± 0.8 | 1.025 [1.022, 1.027] | 1.022 [1.019, 1.025] | 1.000 [1.000, 1.000] | 1.000 [1.000, 1.000] |
| x 37.5um / y 37.5um / alpha 0 / beta 2b | 43.3 ± 0.2 | 87.0 ± 0.7 | 1.250 [1.244, 1.255] | 1.058 [1.054, 1.064] | 1.220 [1.215, 1.225] | 1.035 [1.030, 1.041] |
| x 37.5um / y 37.5um / alpha 0 / beta 3b | 43.1 ± 0.2 | 86.7 ± 0.6 | 1.246 [1.240, 1.251] | 1.054 [1.050, 1.060] | 1.216 [1.212, 1.222] | 1.031 [1.027, 1.038] |
| bending-angle only 6/6/0/4, sub-area | 43.2 ± 0.2 | 86.7 ± 0.7 | 1.248 [1.242, 1.253] | 1.054 [1.049, 1.060] | 1.218 [1.213, 1.223] | 1.031 [1.026, 1.037] |
| x 37.5um / y 37.5um / alpha 0 / beta 5b | 43.2 ± 0.2 | 86.7 ± 0.7 | 1.247 [1.241, 1.252] | 1.054 [1.049, 1.060] | 1.217 [1.212, 1.222] | 1.031 [1.026, 1.037] |
| x 37.5um / y 37.5um / alpha 0 / beta 6b | 43.2 ± 0.2 | 86.7 ± 0.7 | 1.247 [1.241, 1.252] | 1.054 [1.049, 1.060] | 1.217 [1.213, 1.222] | 1.031 [1.026, 1.037] |
| x 37.5um / y 37.5um / alpha 0 / beta 7b | 43.2 ± 0.2 | 86.7 ± 0.7 | 1.247 [1.241, 1.252] | 1.054 [1.049, 1.060] | 1.217 [1.213, 1.222] | 1.031 [1.026, 1.037] |
| x 150um / y 150um / alpha 0 / beta 4b | 77.1 ± 0.3 | 117.6 ± 0.7 | 2.229 [2.217, 2.241] | 1.430 [1.420, 1.439] | 2.175 [2.165, 2.187] | 1.399 [1.388, 1.409] |
| x 75um / y 75um / alpha 0 / beta 4b | 54.8 ± 0.2 | 94.5 ± 0.7 | 1.584 [1.575, 1.592] | 1.149 [1.142, 1.156] | 1.546 [1.539, 1.553] | 1.124 [1.117, 1.132] |
| x 18.75um / y 18.75um / alpha 0 / beta 4b | 37.5 ± 0.2 | 84.4 ± 0.7 | 1.084 [1.081, 1.088] | 1.026 [1.022, 1.030] | 1.058 [1.056, 1.062] | 1.004 [1.001, 1.008] |
| x 9.375um / y 9.375um / alpha 0 / beta 4b | 36.1 ± 0.2 | 84.2 ± 0.7 | 1.043 [1.039, 1.045] | 1.024 [1.020, 1.027] | 1.018 [1.015, 1.020] | 1.002 [0.999, 1.004] |
| x 37.5um / y 37.5um / alpha 0 / beta 2b, one global angle range | 43.3 ± 0.2 | 87.2 ± 0.7 | 1.251 [1.245, 1.256] | 1.061 [1.056, 1.067] | 1.221 [1.216, 1.226] | 1.038 [1.033, 1.044] |
| x 37.5um / y 37.5um / alpha 0 / beta 3b, one global angle range | 43.2 ± 0.2 | 86.7 ± 0.7 | 1.249 [1.244, 1.255] | 1.055 [1.050, 1.061] | 1.219 [1.215, 1.225] | 1.032 [1.027, 1.038] |
| 6/6/0/4 (x 37.5 µm, y 37.5 µm), one global angle range | 43.2 ± 0.2 | 86.7 ± 0.6 | 1.247 [1.241, 1.252] | 1.055 [1.049, 1.060] | 1.217 [1.212, 1.222] | 1.031 [1.027, 1.037] |
| x 37.5um / y 37.5um / alpha 0 / beta 5b, one global angle range | 43.2 ± 0.2 | 86.6 ± 0.7 | 1.247 [1.241, 1.252] | 1.054 [1.049, 1.059] | 1.218 [1.213, 1.223] | 1.031 [1.026, 1.037] |
| x 37.5um / y 37.5um / alpha 0 / beta 6b, one global angle range | 43.2 ± 0.2 | 86.7 ± 0.7 | 1.247 [1.241, 1.252] | 1.055 [1.050, 1.061] | 1.217 [1.212, 1.222] | 1.032 [1.027, 1.038] |
| x 37.5um / y 37.5um / alpha 0 / beta 7b, one global angle range | 43.2 ± 0.2 | 86.7 ± 0.7 | 1.247 [1.241, 1.252] | 1.054 [1.049, 1.060] | 1.217 [1.212, 1.222] | 1.031 [1.027, 1.038] |
| bending-angle only 6/6/0/4, whole sensor | 77.1 ± 0.3 | 117.6 ± 0.7 | 2.229 [2.217, 2.241] | 1.430 [1.420, 1.439] | 2.175 [2.165, 2.187] | 1.399 [1.388, 1.409] |

![bending family](results/ptcap/fig/bending_family_{s}.png)

#### AAAI: allocations with 16 bits in total (sub-area), per-link angle ranges, and their one-global-range twins

| quantization scenario | d0 [µm] | z0 [µm] | d0 ÷ unquantized, no cluster limit | z0 ÷ unquantized, no cluster limit | d0 ÷ network, float | z0 ÷ network, float | share of replicas best among the listed per-link allocations, d0 / z0 |
|---|---|---|---|---|---|---|---|
| 4/4/4/4, sub-area | 78.3 ± 0.3 | 120.4 ± 0.7 | 2.260 [2.247, 2.271] | 1.461 [1.451, 1.471] | 2.201 [2.191, 2.213] | 1.431 [1.422, 1.442] | 0.00 / 0.00 |
| 5/5/3/3 (x 75 µm, y 75 µm) | 55.3 ± 0.3 | 95.8 ± 0.6 | 1.596 [1.588, 1.604] | 1.163 [1.156, 1.169] | 1.554 [1.548, 1.562] | 1.139 [1.133, 1.147] | 0.00 / 0.00 |
| 6/6/2/2 (x 37.5 µm, y 37.5 µm) | 43.5 ± 0.2 | 87.9 ± 0.6 | 1.256 [1.250, 1.262] | 1.067 [1.062, 1.072] | 1.223 [1.219, 1.229] | 1.045 [1.041, 1.051] | 0.00 / 0.00 |
| 5/6/2/3 (x 75 µm, y 37.5 µm) | 43.4 ± 0.2 | 95.9 ± 0.6 | 1.252 [1.246, 1.257] | 1.164 [1.157, 1.170] | 1.219 [1.215, 1.225] | 1.140 [1.134, 1.147] | 0.00 / 0.00 |
| 4/6/3/3 (x 150 µm, y 37.5 µm) | 43.1 ± 0.2 | 119.4 ± 0.6 | 1.246 [1.240, 1.251] | 1.449 [1.439, 1.458] | 1.213 [1.209, 1.219] | 1.419 [1.410, 1.430] | 0.00 / 0.00 |
| 4/7/2/3 (x 150 µm, y 18.75 µm) | 37.5 ± 0.2 | 119.7 ± 0.6 | 1.082 [1.077, 1.086] | 1.452 [1.442, 1.462] | 1.053 [1.050, 1.057] | 1.423 [1.414, 1.434] | 0.00 / 0.00 |
| 5/7/2/2 (x 75 µm, y 18.75 µm) | 37.7 ± 0.2 | 96.0 ± 0.6 | 1.087 [1.083, 1.091] | 1.165 [1.159, 1.172] | 1.059 [1.056, 1.063] | 1.142 [1.136, 1.149] | 0.00 / 0.00 |
| 6/7/0/3 (x 37.5 µm, y 18.75 µm) | 37.8 ± 0.2 | 88.0 ± 0.6 | 1.092 [1.088, 1.096] | 1.068 [1.063, 1.073] | 1.063 [1.060, 1.067] | 1.046 [1.042, 1.051] | 0.00 / 0.00 |
| bending-angle only 6/6/0/4, sub-area | 43.6 ± 0.2 | 87.9 ± 0.6 | 1.258 [1.253, 1.265] | 1.066 [1.061, 1.072] | 1.226 [1.221, 1.232] | 1.044 [1.041, 1.051] | 0.00 / 0.00 |
| 7/7/0/2 (x 18.75 µm, y 18.75 µm) | 37.9 ± 0.2 | 85.8 ± 0.7 | 1.096 [1.091, 1.099] | 1.041 [1.036, 1.045] | 1.067 [1.064, 1.070] | 1.020 [1.016, 1.024] | 0.00 / 0.69 |
| 8/8/0/0 (x 9.375 µm, y 9.375 µm) | 36.5 ± 0.2 | 85.9 ± 0.7 | 1.055 [1.052, 1.058] | 1.043 [1.039, 1.047] | 1.028 [1.025, 1.031] | 1.022 [1.019, 1.026] | 1.00 / 0.31 |
| 4/4/4/4 (x 150 µm, y 150 µm), one global angle range | 78.5 ± 0.3 | 120.6 ± 0.7 | 2.266 [2.254, 2.278] | 1.463 [1.453, 1.473] | 2.207 [2.197, 2.219] | 1.433 [1.424, 1.444] | – |
| 5/5/3/3 (x 75 µm, y 75 µm), one global angle range | 55.5 ± 0.3 | 96.1 ± 0.6 | 1.604 [1.595, 1.612] | 1.166 [1.159, 1.172] | 1.562 [1.555, 1.570] | 1.142 [1.135, 1.149] | – |
| 6/6/2/2 (x 37.5 µm, y 37.5 µm), one global angle range | 43.7 ± 0.2 | 88.3 ± 0.7 | 1.263 [1.257, 1.269] | 1.072 [1.066, 1.077] | 1.230 [1.225, 1.235] | 1.050 [1.045, 1.056] | – |
| 5/6/2/3 (x 75 µm, y 37.5 µm), one global angle range | 43.5 ± 0.2 | 96.2 ± 0.6 | 1.255 [1.250, 1.261] | 1.167 [1.161, 1.174] | 1.222 [1.218, 1.228] | 1.143 [1.138, 1.151] | – |
| 4/6/3/3 (x 150 µm, y 37.5 µm), one global angle range | 43.3 ± 0.2 | 119.7 ± 0.6 | 1.249 [1.244, 1.255] | 1.452 [1.442, 1.462] | 1.216 [1.212, 1.222] | 1.422 [1.413, 1.433] | – |
| 4/7/2/3 (x 150 µm, y 18.75 µm), one global angle range | 37.6 ± 0.2 | 119.9 ± 0.6 | 1.085 [1.080, 1.088] | 1.454 [1.445, 1.464] | 1.057 [1.053, 1.060] | 1.425 [1.415, 1.436] | – |
| 5/7/2/2 (x 75 µm, y 18.75 µm), one global angle range | 37.8 ± 0.2 | 96.5 ± 0.7 | 1.091 [1.087, 1.095] | 1.171 [1.164, 1.177] | 1.063 [1.060, 1.066] | 1.147 [1.141, 1.154] | – |
| 6/7/0/3 (x 37.5 µm, y 18.75 µm), one global angle range | 37.8 ± 0.2 | 88.2 ± 0.6 | 1.092 [1.089, 1.096] | 1.070 [1.064, 1.075] | 1.064 [1.061, 1.068] | 1.048 [1.044, 1.053] | – |
| 6/6/0/4 (x 37.5 µm, y 37.5 µm), one global angle range | 43.6 ± 0.2 | 88.0 ± 0.7 | 1.258 [1.253, 1.265] | 1.068 [1.063, 1.074] | 1.226 [1.222, 1.232] | 1.046 [1.042, 1.052] | – |
| 7/7/0/2 (x 18.75 µm, y 18.75 µm), one global angle range | 37.9 ± 0.2 | 85.9 ± 0.7 | 1.096 [1.092, 1.099] | 1.043 [1.039, 1.047] | 1.067 [1.064, 1.071] | 1.021 [1.018, 1.026] | – |

#### AAAI: bending-angle-only family (comparison only: whether a one-angle refit is implementable is doubtful)

| quantization scenario | d0 [µm] | z0 [µm] | d0 ÷ unquantized, no cluster limit | z0 ÷ unquantized, no cluster limit | d0 ÷ bending-angle only, float (F/F/0/F) | z0 ÷ bending-angle only, float (F/F/0/F) |
|---|---|---|---|---|---|---|
| bending-angle only, float (F/F/0/F) | 35.7 ± 0.2 | 84.8 ± 0.7 | 1.030 [1.027, 1.032] | 1.029 [1.025, 1.032] | 1.000 [1.000, 1.000] | 1.000 [1.000, 1.000] |
| x 37.5um / y 37.5um / alpha 0 / beta 2b | 43.7 ± 0.2 | 88.5 ± 0.7 | 1.261 [1.256, 1.267] | 1.074 [1.068, 1.079] | 1.225 [1.220, 1.230] | 1.044 [1.038, 1.049] |
| x 37.5um / y 37.5um / alpha 0 / beta 3b | 43.6 ± 0.2 | 88.1 ± 0.7 | 1.258 [1.253, 1.264] | 1.069 [1.064, 1.075] | 1.222 [1.217, 1.227] | 1.039 [1.034, 1.044] |
| bending-angle only 6/6/0/4, sub-area | 43.6 ± 0.2 | 87.9 ± 0.6 | 1.258 [1.253, 1.265] | 1.066 [1.061, 1.072] | 1.222 [1.217, 1.228] | 1.036 [1.032, 1.041] |
| x 37.5um / y 37.5um / alpha 0 / beta 5b | 43.6 ± 0.2 | 88.1 ± 0.7 | 1.259 [1.253, 1.265] | 1.069 [1.064, 1.074] | 1.223 [1.218, 1.228] | 1.039 [1.034, 1.044] |
| x 37.5um / y 37.5um / alpha 0 / beta 6b | 43.6 ± 0.2 | 88.0 ± 0.7 | 1.259 [1.253, 1.265] | 1.068 [1.063, 1.073] | 1.223 [1.218, 1.228] | 1.038 [1.033, 1.043] |
| x 37.5um / y 37.5um / alpha 0 / beta 7b | 43.6 ± 0.2 | 88.0 ± 0.7 | 1.259 [1.253, 1.265] | 1.068 [1.063, 1.073] | 1.223 [1.218, 1.228] | 1.038 [1.033, 1.043] |
| x 150um / y 150um / alpha 0 / beta 4b | 78.8 ± 0.3 | 121.6 ± 0.7 | 2.275 [2.264, 2.287] | 1.476 [1.466, 1.486] | 2.210 [2.199, 2.221] | 1.434 [1.425, 1.444] |
| x 75um / y 75um / alpha 0 / beta 4b | 55.6 ± 0.3 | 96.3 ± 0.6 | 1.605 [1.596, 1.612] | 1.169 [1.163, 1.176] | 1.559 [1.551, 1.565] | 1.136 [1.130, 1.143] |
| x 18.75um / y 18.75um / alpha 0 / beta 4b | 37.8 ± 0.2 | 85.2 ± 0.7 | 1.090 [1.086, 1.094] | 1.033 [1.029, 1.037] | 1.059 [1.055, 1.062] | 1.004 [1.001, 1.008] |
| x 9.375um / y 9.375um / alpha 0 / beta 4b | 36.2 ± 0.2 | 84.9 ± 0.7 | 1.046 [1.043, 1.050] | 1.030 [1.026, 1.034] | 1.016 [1.013, 1.019] | 1.001 [0.999, 1.004] |
| x 37.5um / y 37.5um / alpha 0 / beta 2b, one global angle range | 43.8 ± 0.2 | 88.6 ± 0.7 | 1.265 [1.259, 1.270] | 1.075 [1.070, 1.081] | 1.228 [1.223, 1.233] | 1.045 [1.040, 1.050] |
| x 37.5um / y 37.5um / alpha 0 / beta 3b, one global angle range | 43.7 ± 0.2 | 88.1 ± 0.7 | 1.261 [1.256, 1.268] | 1.069 [1.064, 1.075] | 1.225 [1.220, 1.231] | 1.039 [1.035, 1.044] |
| 6/6/0/4 (x 37.5 µm, y 37.5 µm), one global angle range | 43.6 ± 0.2 | 88.0 ± 0.7 | 1.258 [1.253, 1.265] | 1.068 [1.063, 1.074] | 1.222 [1.217, 1.228] | 1.038 [1.033, 1.043] |
| x 37.5um / y 37.5um / alpha 0 / beta 5b, one global angle range | 43.6 ± 0.2 | 88.0 ± 0.6 | 1.259 [1.253, 1.265] | 1.068 [1.063, 1.073] | 1.223 [1.218, 1.228] | 1.038 [1.033, 1.043] |
| x 37.5um / y 37.5um / alpha 0 / beta 6b, one global angle range | 43.6 ± 0.2 | 88.1 ± 0.7 | 1.259 [1.254, 1.265] | 1.069 [1.063, 1.074] | 1.223 [1.218, 1.229] | 1.038 [1.034, 1.043] |
| x 37.5um / y 37.5um / alpha 0 / beta 7b, one global angle range | 43.6 ± 0.2 | 88.0 ± 0.7 | 1.259 [1.254, 1.265] | 1.068 [1.063, 1.074] | 1.223 [1.218, 1.229] | 1.038 [1.034, 1.043] |
| bending-angle only 6/6/0/4, whole sensor | 78.8 ± 0.3 | 121.6 ± 0.7 | 2.275 [2.264, 2.287] | 1.476 [1.466, 1.486] | 2.210 [2.199, 2.221] | 1.434 [1.425, 1.444] |

![bending family](results/ptcap/fig/bending_family_{s}.png)

#### IAAA: allocations with 16 bits in total (sub-area), per-link angle ranges, and their one-global-range twins

| quantization scenario | d0 [µm] | z0 [µm] | d0 ÷ unquantized, no cluster limit | z0 ÷ unquantized, no cluster limit | d0 ÷ network, float | z0 ÷ network, float | share of replicas best among the listed per-link allocations, d0 / z0 |
|---|---|---|---|---|---|---|---|
| 4/4/4/4, sub-area | 128.7 ± 0.6 | 227.6 ± 1.5 | 1.588 [1.580, 1.596] | 1.243 [1.236, 1.250] | 1.576 [1.567, 1.584] | 1.243 [1.236, 1.251] | 0.00 / 0.00 |
| 5/5/3/3 (x 75 µm, y 75 µm) | 102.6 ± 0.5 | 197.2 ± 1.6 | 1.266 [1.260, 1.272] | 1.077 [1.071, 1.083] | 1.256 [1.250, 1.262] | 1.077 [1.071, 1.083] | 0.00 / 0.00 |
| 6/6/2/2 (x 37.5 µm, y 37.5 µm) | 89.7 ± 0.4 | 187.9 ± 1.6 | 1.106 [1.102, 1.111] | 1.026 [1.022, 1.031] | 1.098 [1.093, 1.102] | 1.026 [1.022, 1.031] | 0.00 / 0.00 |
| 5/6/2/3 (x 75 µm, y 37.5 µm) | 89.3 ± 0.4 | 198.7 ± 1.6 | 1.102 [1.098, 1.107] | 1.085 [1.079, 1.091] | 1.094 [1.090, 1.099] | 1.085 [1.079, 1.092] | 0.00 / 0.00 |
| 4/6/3/3 (x 150 µm, y 37.5 µm) | 89.2 ± 0.4 | 229.8 ± 1.8 | 1.101 [1.096, 1.105] | 1.255 [1.247, 1.263] | 1.092 [1.087, 1.096] | 1.255 [1.248, 1.264] | 0.00 / 0.00 |
| 4/7/2/3 (x 150 µm, y 18.75 µm) | 83.6 ± 0.4 | 231.1 ± 1.9 | 1.031 [1.027, 1.035] | 1.262 [1.254, 1.271] | 1.024 [1.020, 1.027] | 1.262 [1.254, 1.271] | 0.06 / 0.00 |
| 5/7/2/2 (x 75 µm, y 18.75 µm) | 84.0 ± 0.5 | 198.8 ± 1.6 | 1.036 [1.032, 1.040] | 1.086 [1.080, 1.091] | 1.028 [1.024, 1.032] | 1.086 [1.080, 1.092] | 0.00 / 0.00 |
| 6/7/0/3 (x 37.5 µm, y 18.75 µm) | 83.8 ± 0.4 | 188.5 ± 1.7 | 1.034 [1.030, 1.038] | 1.029 [1.025, 1.034] | 1.026 [1.022, 1.030] | 1.029 [1.025, 1.034] | 0.01 / 0.00 |
| bending-angle only 6/6/0/4, sub-area | 89.4 ± 0.4 | 187.3 ± 1.6 | 1.103 [1.098, 1.107] | 1.023 [1.018, 1.028] | 1.094 [1.090, 1.099] | 1.023 [1.019, 1.028] | 0.00 / 0.02 |
| 7/7/0/2 (x 18.75 µm, y 18.75 µm) | 84.2 ± 0.5 | 186.0 ± 1.6 | 1.039 [1.035, 1.043] | 1.016 [1.011, 1.019] | 1.031 [1.027, 1.035] | 1.016 [1.011, 1.019] | 0.00 / 0.81 |
| 8/8/0/0 (x 9.375 µm, y 9.375 µm) | 83.1 ± 0.5 | 186.5 ± 1.5 | 1.026 [1.022, 1.029] | 1.018 [1.015, 1.022] | 1.018 [1.015, 1.021] | 1.018 [1.015, 1.022] | 0.93 / 0.17 |
| 4/4/4/4 (x 150 µm, y 150 µm), one global angle range | 129.0 ± 0.6 | 227.8 ± 1.5 | 1.591 [1.582, 1.600] | 1.244 [1.237, 1.252] | 1.579 [1.570, 1.587] | 1.244 [1.237, 1.252] | – |
| 5/5/3/3 (x 75 µm, y 75 µm), one global angle range | 102.7 ± 0.5 | 197.5 ± 1.6 | 1.267 [1.261, 1.273] | 1.078 [1.073, 1.084] | 1.257 [1.251, 1.264] | 1.078 [1.073, 1.085] | – |
| 6/6/2/2 (x 37.5 µm, y 37.5 µm), one global angle range | 89.5 ± 0.4 | 188.8 ± 1.7 | 1.105 [1.100, 1.109] | 1.031 [1.026, 1.036] | 1.097 [1.092, 1.100] | 1.031 [1.026, 1.036] | – |
| 5/6/2/3 (x 75 µm, y 37.5 µm), one global angle range | 89.5 ± 0.4 | 198.0 ± 1.7 | 1.104 [1.100, 1.109] | 1.081 [1.076, 1.088] | 1.096 [1.092, 1.100] | 1.081 [1.076, 1.088] | – |
| 4/6/3/3 (x 150 µm, y 37.5 µm), one global angle range | 89.3 ± 0.4 | 229.4 ± 1.8 | 1.102 [1.097, 1.106] | 1.253 [1.246, 1.261] | 1.094 [1.089, 1.097] | 1.253 [1.246, 1.262] | – |
| 4/7/2/3 (x 150 µm, y 18.75 µm), one global angle range | 83.9 ± 0.4 | 231.1 ± 2.0 | 1.035 [1.030, 1.038] | 1.262 [1.254, 1.270] | 1.027 [1.022, 1.030] | 1.262 [1.254, 1.271] | – |
| 5/7/2/2 (x 75 µm, y 18.75 µm), one global angle range | 84.1 ± 0.5 | 199.7 ± 1.6 | 1.038 [1.034, 1.042] | 1.090 [1.085, 1.097] | 1.030 [1.026, 1.034] | 1.090 [1.085, 1.097] | – |
| 6/7/0/3 (x 37.5 µm, y 18.75 µm), one global angle range | 84.1 ± 0.5 | 188.3 ± 1.7 | 1.038 [1.034, 1.041] | 1.028 [1.023, 1.033] | 1.030 [1.026, 1.033] | 1.028 [1.024, 1.033] | – |
| 6/6/0/4 (x 37.5 µm, y 37.5 µm), one global angle range | 89.5 ± 0.4 | 187.1 ± 1.5 | 1.104 [1.100, 1.109] | 1.022 [1.017, 1.026] | 1.096 [1.092, 1.100] | 1.022 [1.017, 1.026] | – |
| 7/7/0/2 (x 18.75 µm, y 18.75 µm), one global angle range | 84.3 ± 0.5 | 185.9 ± 1.6 | 1.040 [1.036, 1.044] | 1.015 [1.011, 1.018] | 1.032 [1.029, 1.036] | 1.015 [1.011, 1.019] | – |

#### IAAA: bending-angle-only family (comparison only: whether a one-angle refit is implementable is doubtful)

| quantization scenario | d0 [µm] | z0 [µm] | d0 ÷ unquantized, no cluster limit | z0 ÷ unquantized, no cluster limit | d0 ÷ bending-angle only, float (F/F/0/F) | z0 ÷ bending-angle only, float (F/F/0/F) |
|---|---|---|---|---|---|---|
| bending-angle only, float (F/F/0/F) | 81.8 ± 0.4 | 184.1 ± 1.5 | 1.009 [1.006, 1.011] | 1.005 [1.002, 1.008] | 1.000 [1.000, 1.000] | 1.000 [1.000, 1.000] |
| x 37.5um / y 37.5um / alpha 0 / beta 2b | 89.7 ± 0.4 | 188.8 ± 1.6 | 1.107 [1.102, 1.112] | 1.031 [1.026, 1.036] | 1.098 [1.094, 1.102] | 1.025 [1.022, 1.030] |
| x 37.5um / y 37.5um / alpha 0 / beta 3b | 89.5 ± 0.5 | 187.9 ± 1.6 | 1.104 [1.099, 1.108] | 1.026 [1.022, 1.030] | 1.094 [1.090, 1.098] | 1.020 [1.017, 1.025] |
| bending-angle only 6/6/0/4, sub-area | 89.4 ± 0.4 | 187.3 ± 1.6 | 1.103 [1.098, 1.107] | 1.023 [1.018, 1.028] | 1.093 [1.089, 1.097] | 1.017 [1.014, 1.022] |
| x 37.5um / y 37.5um / alpha 0 / beta 5b | 89.4 ± 0.4 | 187.3 ± 1.6 | 1.103 [1.098, 1.108] | 1.023 [1.018, 1.027] | 1.094 [1.090, 1.098] | 1.017 [1.014, 1.022] |
| x 37.5um / y 37.5um / alpha 0 / beta 6b | 89.5 ± 0.4 | 187.6 ± 1.6 | 1.104 [1.099, 1.108] | 1.024 [1.020, 1.029] | 1.095 [1.090, 1.098] | 1.019 [1.016, 1.024] |
| x 37.5um / y 37.5um / alpha 0 / beta 7b | 89.4 ± 0.4 | 187.4 ± 1.6 | 1.103 [1.098, 1.107] | 1.023 [1.019, 1.028] | 1.093 [1.089, 1.097] | 1.018 [1.014, 1.022] |
| x 150um / y 150um / alpha 0 / beta 4b | 129.3 ± 0.6 | 229.4 ± 1.7 | 1.596 [1.587, 1.604] | 1.252 [1.245, 1.261] | 1.582 [1.574, 1.589] | 1.246 [1.239, 1.254] |
| x 75um / y 75um / alpha 0 / beta 4b | 102.9 ± 0.5 | 198.0 ± 1.6 | 1.269 [1.263, 1.276] | 1.081 [1.076, 1.087] | 1.258 [1.252, 1.265] | 1.076 [1.071, 1.082] |
| x 18.75um / y 18.75um / alpha 0 / beta 4b | 83.6 ± 0.4 | 184.7 ± 1.7 | 1.032 [1.028, 1.035] | 1.008 [1.003, 1.012] | 1.023 [1.019, 1.026] | 1.003 [0.999, 1.006] |
| x 9.375um / y 9.375um / alpha 0 / beta 4b | 82.5 ± 0.5 | 183.9 ± 1.7 | 1.017 [1.014, 1.020] | 1.004 [1.000, 1.008] | 1.009 [1.006, 1.011] | 0.999 [0.996, 1.002] |
| x 37.5um / y 37.5um / alpha 0 / beta 2b, one global angle range | 89.5 ± 0.4 | 188.9 ± 1.6 | 1.104 [1.099, 1.108] | 1.032 [1.027, 1.036] | 1.095 [1.090, 1.098] | 1.026 [1.022, 1.031] |
| x 37.5um / y 37.5um / alpha 0 / beta 3b, one global angle range | 89.4 ± 0.4 | 187.8 ± 1.7 | 1.103 [1.098, 1.108] | 1.026 [1.022, 1.031] | 1.093 [1.090, 1.098] | 1.020 [1.017, 1.026] |
| 6/6/0/4 (x 37.5 µm, y 37.5 µm), one global angle range | 89.5 ± 0.4 | 187.1 ± 1.5 | 1.104 [1.100, 1.109] | 1.022 [1.017, 1.026] | 1.095 [1.091, 1.099] | 1.016 [1.013, 1.021] |
| x 37.5um / y 37.5um / alpha 0 / beta 5b, one global angle range | 89.3 ± 0.4 | 187.3 ± 1.6 | 1.102 [1.097, 1.107] | 1.023 [1.018, 1.028] | 1.093 [1.088, 1.097] | 1.017 [1.014, 1.022] |
| x 37.5um / y 37.5um / alpha 0 / beta 6b, one global angle range | 89.4 ± 0.4 | 187.3 ± 1.6 | 1.103 [1.098, 1.107] | 1.023 [1.018, 1.028] | 1.093 [1.089, 1.097] | 1.018 [1.014, 1.022] |
| x 37.5um / y 37.5um / alpha 0 / beta 7b, one global angle range | 89.4 ± 0.4 | 187.4 ± 1.6 | 1.103 [1.098, 1.107] | 1.023 [1.019, 1.028] | 1.093 [1.089, 1.097] | 1.018 [1.014, 1.022] |
| bending-angle only 6/6/0/4, whole sensor | 129.3 ± 0.6 | 229.4 ± 1.7 | 1.596 [1.587, 1.604] | 1.252 [1.245, 1.261] | 1.582 [1.574, 1.589] | 1.246 [1.239, 1.254] |

![bending family](results/ptcap/fig/bending_family_{s}.png)

## 5. Controls

#### AAAA: controls (ratio = control ÷ its base quantization scenario, same tracks)

| control | base quantization scenario | d0 [µm] | d0 ratio | z0 [µm] | z0 ratio | correct cluster attached, innermost (base) |
|---|---|---|---|---|---|---|
| v3 window unchanged | 4/4/4/4, sub-area | 77.0 ± 0.3 | 1.005 [1.004, 1.006] | 117.3 ± 0.7 | 1.007 [1.006, 1.007] | 0.9255 (0.9303) |
| flagged angles unusable | 4/4/4/4, sub-area | 76.6 ± 0.3 | 1.000 [0.999, 1.000] | 116.7 ± 0.7 | 1.001 [1.001, 1.002] | 0.9304 (0.9303) |
| all clusters sent (no cap of three per sub-area) | 4/4/4/4, sub-area | 76.0 ± 0.3 | 0.992 [0.991, 0.993] | 115.4 ± 0.7 | 0.990 [0.989, 0.991] | 0.9437 (0.9303) |
| cap of three chosen at random (the first scan's rule) | 4/4/4/4, sub-area | 77.0 ± 0.3 | 1.005 [1.004, 1.006] | 117.1 ± 0.7 | 1.005 [1.004, 1.006] | 0.9245 (0.9303) |
| one global angle range | 4/4/4/4, sub-area | 76.7 ± 0.3 | 1.002 [1.001, 1.003] | 116.3 ± 0.7 | 0.998 [0.997, 1.000] | 0.9305 (0.9303) |
| v3 window unchanged | bending-angle only 6/6/0/4, sub-area | 43.2 ± 0.2 | 1.001 [1.001, 1.002] | 86.9 ± 0.7 | 1.003 [1.002, 1.004] | 0.9148 (0.9164) |
| flagged angles unusable | bending-angle only 6/6/0/4, sub-area | 43.2 ± 0.2 | 1.001 [1.000, 1.001] | 86.8 ± 0.7 | 1.002 [1.001, 1.003] | 0.9158 (0.9164) |
| all clusters sent (no cap of three per sub-area) | bending-angle only 6/6/0/4, sub-area | 42.8 ± 0.2 | 0.990 [0.990, 0.992] | 85.8 ± 0.6 | 0.990 [0.989, 0.991] | 0.9298 (0.9164) |
| cap of three chosen at random (the first scan's rule) | bending-angle only 6/6/0/4, sub-area | 43.4 ± 0.2 | 1.004 [1.003, 1.005] | 87.1 ± 0.7 | 1.005 [1.004, 1.006] | 0.9108 (0.9164) |
| one global angle range | bending-angle only 6/6/0/4, sub-area | 43.2 ± 0.2 | 0.999 [0.998, 1.000] | 86.7 ± 0.6 | 1.000 [0.999, 1.002] | 0.9167 (0.9164) |
| all clusters sent (no cap of three per sub-area) | network, float | 35.0 ± 0.2 | 0.988 [0.987, 0.989] | 82.6 ± 0.7 | 0.987 [0.986, 0.989] | 0.9247 (0.9113) |
| cap of three chosen at random (the first scan's rule) | network, float | 35.6 ± 0.2 | 1.004 [1.004, 1.006] | 84.1 ± 0.7 | 1.006 [1.003, 1.006] | 0.9058 (0.9113) |
| all clusters sent (no cap of three per sub-area) | 4/4/4/4, whole sensor | 180.1 ± 0.7 | 0.992 [0.991, 0.993] | 248.3 ± 1.1 | 0.992 [0.991, 0.993] | 0.9305 (0.9198) |
| all clusters sent (no cap of three per sub-area) | bending-angle only, float (F/F/0/F) | 35.1 ± 0.2 | 0.989 [0.988, 0.990] | 83.0 ± 0.7 | 0.987 [0.986, 0.989] | 0.9235 (0.9102) |
| no angles at all, float positions (F/F/0/0) | network, float | 35.7 ± 0.2 | 1.007 [1.005, 1.009] | 84.7 ± 0.7 | 1.013 [1.009, 1.015] | 0.9073 (0.9113) |
| 8/8/0/0 against float positions without angles | positions only, float (F/F/0/0) | 36.4 ± 0.2 | 1.019 [1.016, 1.021] | 84.7 ± 0.7 | 1.001 [0.999, 1.004] | 0.9076 (0.9073) |
| position errors scaled to the network (forecast; positions unchanged) | network, float | 35.8 ± 0.2 | 1.009 [1.008, 1.012] | 85.3 ± 0.7 | 1.020 [1.017, 1.023] | 0.9038 (0.9113) |
| position errors scaled to the network (forecast; positions unchanged) | bending-angle only, float (F/F/0/F) | 35.8 ± 0.2 | 1.010 [1.009, 1.012] | 85.7 ± 0.7 | 1.020 [1.017, 1.024] | 0.9029 (0.9102) |

#### AAAA: Gaussian noise in place of quantization (same single-hit variance), judged in RMS on forced refits

D = RMS(noise) ÷ RMS(quantized) − 1 on the clusters "unquantized, no cluster limit" accepted, residuals inside 5 × the 68 % width of "network, float"; minor if |D| > max(3 %, 3 sd). The 68 % width ratio is the expected shape effect (a uniform error has a 68 % width 1.18 × its RMS... of the added term only).

| point | quantity, cell | RMS noise [µm] | RMS quantized [µm] | D ± sd | flag |
|---|---|---|---|---|---|
| y step 150 um | d0, |eta| 0-1.1 | 53.4 | 54.4 | -0.018 ± 0.005 |  |
| y step 150 um | d0, |eta| 1.1-1.8 | 70.6 | 71.7 | -0.016 ± 0.006 |  |
| y step 150 um | d0, |eta| 1.8-2.4 | 88.9 | 89.9 | -0.011 ± 0.007 |  |
| y step 150 um | d0, forced 68 % width, noise / quantized (shape effect) | – | – | ratio 0.977 [0.973, 0.983] | |
| y step 150 um | d0, free-running 68 % width, noise / quantized | – | – | ratio 0.977 [0.972, 0.982] | |
| y step 150 um | z0, |eta| 0-1.1 | 45.8 | 45.7 | +0.001 ± 0.002 |  |
| y step 150 um | z0, |eta| 1.1-1.8 | 106.9 | 106.8 | +0.001 ± 0.005 |  |
| y step 150 um | z0, |eta| 1.8-2.4 | 265.1 | 264.2 | +0.003 ± 0.005 |  |
| y step 150 um | z0, forced 68 % width, noise / quantized (shape effect) | – | – | ratio 0.994 [0.989, 0.999] | |
| y step 150 um | z0, free-running 68 % width, noise / quantized | – | – | ratio 0.990 [0.986, 0.995] | |
| y step 37.5 um | d0, |eta| 0-1.1 | 33.5 | 33.5 | +0.000 ± 0.004 |  |
| y step 37.5 um | d0, |eta| 1.1-1.8 | 47.2 | 47.2 | +0.000 ± 0.005 |  |
| y step 37.5 um | d0, |eta| 1.8-2.4 | 62.7 | 62.9 | -0.004 ± 0.006 |  |
| y step 37.5 um | d0, forced 68 % width, noise / quantized (shape effect) | – | – | ratio 0.992 [0.988, 0.996] | |
| y step 37.5 um | d0, free-running 68 % width, noise / quantized | – | – | ratio 0.995 [0.991, 1.000] | |
| y step 37.5 um | z0, |eta| 0-1.1 | 45.3 | 45.2 | +0.002 ± 0.002 |  |
| y step 37.5 um | z0, |eta| 1.1-1.8 | 104.5 | 104.5 | +0.000 ± 0.003 |  |
| y step 37.5 um | z0, |eta| 1.8-2.4 | 258.1 | 257.4 | +0.003 ± 0.003 |  |
| y step 37.5 um | z0, forced 68 % width, noise / quantized (shape effect) | – | – | ratio 0.994 [0.991, 0.999] | |
| y step 37.5 um | z0, free-running 68 % width, noise / quantized | – | – | ratio 0.997 [0.993, 1.001] | |
| x step 150 um | d0, |eta| 0-1.1 | 28.1 | 28.1 | +0.001 ± 0.001 |  |
| x step 150 um | d0, |eta| 1.1-1.8 | 42.9 | 42.9 | +0.001 ± 0.002 |  |
| x step 150 um | d0, |eta| 1.8-2.4 | 58.8 | 58.8 | +0.001 ± 0.002 |  |
| x step 150 um | d0, forced 68 % width, noise / quantized (shape effect) | – | – | ratio 1.001 [0.999, 1.002] | |
| x step 150 um | d0, free-running 68 % width, noise / quantized | – | – | ratio 1.002 [1.001, 1.004] | |
| x step 150 um | z0, |eta| 0-1.1 | 68.0 | 68.6 | -0.009 ± 0.005 |  |
| x step 150 um | z0, |eta| 1.1-1.8 | 124.5 | 124.2 | +0.002 ± 0.006 |  |
| x step 150 um | z0, |eta| 1.8-2.4 | 279.8 | 279.9 | -0.000 ± 0.007 |  |
| x step 150 um | z0, forced 68 % width, noise / quantized (shape effect) | – | – | ratio 0.989 [0.984, 0.994] | |
| x step 150 um | z0, free-running 68 % width, noise / quantized | – | – | ratio 0.985 [0.980, 0.990] | |
| x step 37.5 um | d0, |eta| 0-1.1 | 28.1 | 28.1 | +0.000 ± 0.000 |  |
| x step 37.5 um | d0, |eta| 1.1-1.8 | 42.9 | 42.9 | -0.000 ± 0.001 |  |
| x step 37.5 um | d0, |eta| 1.8-2.4 | 58.8 | 58.7 | +0.001 ± 0.001 |  |
| x step 37.5 um | d0, forced 68 % width, noise / quantized (shape effect) | – | – | ratio 1.001 [1.000, 1.002] | |
| x step 37.5 um | d0, free-running 68 % width, noise / quantized | – | – | ratio 1.001 [1.000, 1.002] | |
| x step 37.5 um | z0, |eta| 0-1.1 | 47.7 | 47.6 | +0.002 ± 0.003 |  |
| x step 37.5 um | z0, |eta| 1.1-1.8 | 106.1 | 106.1 | -0.000 ± 0.003 |  |
| x step 37.5 um | z0, |eta| 1.8-2.4 | 259.1 | 258.9 | +0.000 ± 0.003 |  |
| x step 37.5 um | z0, forced 68 % width, noise / quantized (shape effect) | – | – | ratio 0.999 [0.996, 1.004] | |
| x step 37.5 um | z0, free-running 68 % width, noise / quantized | – | – | ratio 0.997 [0.993, 1.001] | |

#### AAAI: controls (ratio = control ÷ its base quantization scenario, same tracks)

| control | base quantization scenario | d0 [µm] | d0 ratio | z0 [µm] | z0 ratio | correct cluster attached, innermost (base) |
|---|---|---|---|---|---|---|
| v3 window unchanged | 4/4/4/4, sub-area | 78.5 ± 0.3 | 1.003 [1.003, 1.004] | 121.0 ± 0.7 | 1.005 [1.004, 1.007] | 0.9241 (0.9282) |
| flagged angles unusable | 4/4/4/4, sub-area | 78.3 ± 0.3 | 1.000 [1.000, 1.001] | 120.5 ± 0.7 | 1.001 [1.000, 1.002] | 0.9283 (0.9282) |
| all clusters sent (no cap of three per sub-area) | 4/4/4/4, sub-area | 77.6 ± 0.3 | 0.992 [0.991, 0.993] | 119.0 ± 0.7 | 0.988 [0.987, 0.990] | 0.9417 (0.9282) |
| cap of three chosen at random (the first scan's rule) | 4/4/4/4, sub-area | 78.6 ± 0.3 | 1.004 [1.004, 1.006] | 121.1 ± 0.8 | 1.006 [1.004, 1.007] | 0.9226 (0.9282) |
| one global angle range | 4/4/4/4, sub-area | 78.5 ± 0.3 | 1.003 [1.001, 1.004] | 120.6 ± 0.7 | 1.001 [0.999, 1.003] | 0.9274 (0.9282) |
| v3 window unchanged | bending-angle only 6/6/0/4, sub-area | 43.7 ± 0.2 | 1.002 [1.001, 1.002] | 88.1 ± 0.7 | 1.002 [1.002, 1.003] | 0.9139 (0.9152) |
| flagged angles unusable | bending-angle only 6/6/0/4, sub-area | 43.6 ± 0.2 | 1.000 [1.000, 1.001] | 88.0 ± 0.6 | 1.001 [1.001, 1.002] | 0.9148 (0.9152) |
| all clusters sent (no cap of three per sub-area) | bending-angle only 6/6/0/4, sub-area | 43.1 ± 0.2 | 0.989 [0.988, 0.990] | 86.8 ± 0.6 | 0.988 [0.986, 0.989] | 0.9288 (0.9152) |
| cap of three chosen at random (the first scan's rule) | bending-angle only 6/6/0/4, sub-area | 43.9 ± 0.2 | 1.006 [1.004, 1.007] | 88.5 ± 0.7 | 1.007 [1.005, 1.008] | 0.9096 (0.9152) |
| one global angle range | bending-angle only 6/6/0/4, sub-area | 43.6 ± 0.2 | 1.000 [0.999, 1.001] | 88.0 ± 0.7 | 1.002 [1.000, 1.003] | 0.9157 (0.9152) |
| all clusters sent (no cap of three per sub-area) | network, float | 35.1 ± 0.2 | 0.987 [0.986, 0.989] | 82.8 ± 0.7 | 0.985 [0.984, 0.987] | 0.9260 (0.9124) |
| cap of three chosen at random (the first scan's rule) | network, float | 35.7 ± 0.2 | 1.004 [1.003, 1.005] | 84.6 ± 0.7 | 1.006 [1.004, 1.008] | 0.9068 (0.9124) |
| all clusters sent (no cap of three per sub-area) | 4/4/4/4, whole sensor | 182.2 ± 0.7 | 0.993 [0.991, 0.993] | 252.1 ± 1.3 | 0.991 [0.989, 0.992] | 0.9257 (0.9150) |
| all clusters sent (no cap of three per sub-area) | bending-angle only, float (F/F/0/F) | 35.2 ± 0.2 | 0.988 [0.987, 0.989] | 83.5 ± 0.7 | 0.985 [0.983, 0.986] | 0.9230 (0.9095) |
| no angles at all, float positions (F/F/0/0) | network, float | 36.0 ± 0.2 | 1.012 [1.010, 1.014] | 85.6 ± 0.7 | 1.018 [1.016, 1.022] | 0.9059 (0.9124) |
| 8/8/0/0 against float positions without angles | positions only, float (F/F/0/0) | 36.5 ± 0.2 | 1.016 [1.014, 1.019] | 85.9 ± 0.7 | 1.003 [1.001, 1.006] | 0.9067 (0.9059) |
| position errors scaled to the network (forecast; positions unchanged) | network, float | 35.8 ± 0.2 | 1.007 [1.006, 1.009] | 85.4 ± 0.7 | 1.015 [1.013, 1.019] | 0.9066 (0.9124) |
| position errors scaled to the network (forecast; positions unchanged) | bending-angle only, float (F/F/0/F) | 35.9 ± 0.2 | 1.008 [1.006, 1.009] | 86.1 ± 0.7 | 1.016 [1.012, 1.018] | 0.9040 (0.9095) |

#### AAAI: Gaussian noise in place of quantization (same single-hit variance), judged in RMS on forced refits

D = RMS(noise) ÷ RMS(quantized) − 1 on the clusters "unquantized, no cluster limit" accepted, residuals inside 5 × the 68 % width of "network, float"; minor if |D| > max(3 %, 3 sd). The 68 % width ratio is the expected shape effect (a uniform error has a 68 % width 1.18 × its RMS... of the added term only).

| point | quantity, cell | RMS noise [µm] | RMS quantized [µm] | D ± sd | flag |
|---|---|---|---|---|---|
| y step 150 um | d0, |eta| 0-1.1 | 53.6 | 54.7 | -0.022 ± 0.004 |  |
| y step 150 um | d0, |eta| 1.1-1.8 | 70.3 | 71.5 | -0.016 ± 0.006 |  |
| y step 150 um | d0, |eta| 1.8-2.4 | 91.0 | 92.3 | -0.014 ± 0.008 |  |
| y step 150 um | d0, forced 68 % width, noise / quantized (shape effect) | – | – | ratio 0.973 [0.969, 0.978] | |
| y step 150 um | d0, free-running 68 % width, noise / quantized | – | – | ratio 0.973 [0.968, 0.977] | |
| y step 150 um | z0, |eta| 0-1.1 | 46.6 | 46.8 | -0.004 ± 0.002 |  |
| y step 150 um | z0, |eta| 1.1-1.8 | 106.2 | 106.0 | +0.002 ± 0.005 |  |
| y step 150 um | z0, |eta| 1.8-2.4 | 271.6 | 270.8 | +0.003 ± 0.005 |  |
| y step 150 um | z0, forced 68 % width, noise / quantized (shape effect) | – | – | ratio 0.993 [0.988, 0.997] | |
| y step 150 um | z0, free-running 68 % width, noise / quantized | – | – | ratio 0.990 [0.986, 0.996] | |
| y step 37.5 um | d0, |eta| 0-1.1 | 33.6 | 33.6 | -0.000 ± 0.004 |  |
| y step 37.5 um | d0, |eta| 1.1-1.8 | 47.1 | 47.0 | +0.001 ± 0.005 |  |
| y step 37.5 um | d0, |eta| 1.8-2.4 | 63.8 | 64.8 | -0.015 ± 0.006 |  |
| y step 37.5 um | d0, forced 68 % width, noise / quantized (shape effect) | – | – | ratio 0.992 [0.988, 0.996] | |
| y step 37.5 um | d0, free-running 68 % width, noise / quantized | – | – | ratio 0.994 [0.989, 0.998] | |
| y step 37.5 um | z0, |eta| 0-1.1 | 46.2 | 46.2 | -0.000 ± 0.002 |  |
| y step 37.5 um | z0, |eta| 1.1-1.8 | 103.7 | 103.5 | +0.002 ± 0.004 |  |
| y step 37.5 um | z0, |eta| 1.8-2.4 | 263.6 | 263.2 | +0.001 ± 0.003 |  |
| y step 37.5 um | z0, forced 68 % width, noise / quantized (shape effect) | – | – | ratio 0.996 [0.992, 0.999] | |
| y step 37.5 um | z0, free-running 68 % width, noise / quantized | – | – | ratio 0.999 [0.995, 1.002] | |
| x step 150 um | d0, |eta| 0-1.1 | 28.0 | 28.0 | +0.000 ± 0.000 |  |
| x step 150 um | d0, |eta| 1.1-1.8 | 42.6 | 42.6 | -0.001 ± 0.002 |  |
| x step 150 um | d0, |eta| 1.8-2.4 | 60.4 | 60.5 | -0.001 ± 0.003 |  |
| x step 150 um | d0, forced 68 % width, noise / quantized (shape effect) | – | – | ratio 1.000 [0.999, 1.002] | |
| x step 150 um | d0, free-running 68 % width, noise / quantized | – | – | ratio 1.001 [1.000, 1.003] | |
| x step 150 um | z0, |eta| 0-1.1 | 71.4 | 72.4 | -0.013 ± 0.005 |  |
| x step 150 um | z0, |eta| 1.1-1.8 | 123.7 | 123.9 | -0.002 ± 0.006 |  |
| x step 150 um | z0, |eta| 1.8-2.4 | 287.5 | 289.0 | -0.005 ± 0.007 |  |
| x step 150 um | z0, forced 68 % width, noise / quantized (shape effect) | – | – | ratio 0.988 [0.983, 0.993] | |
| x step 150 um | z0, free-running 68 % width, noise / quantized | – | – | ratio 0.987 [0.982, 0.991] | |
| x step 37.5 um | d0, |eta| 0-1.1 | 28.0 | 28.1 | -0.000 ± 0.000 |  |
| x step 37.5 um | d0, |eta| 1.1-1.8 | 42.5 | 42.5 | -0.000 ± 0.001 |  |
| x step 37.5 um | d0, |eta| 1.8-2.4 | 60.3 | 60.4 | -0.001 ± 0.001 |  |
| x step 37.5 um | d0, forced 68 % width, noise / quantized (shape effect) | – | – | ratio 1.001 [1.000, 1.002] | |
| x step 37.5 um | d0, free-running 68 % width, noise / quantized | – | – | ratio 0.999 [0.998, 1.000] | |
| x step 37.5 um | z0, |eta| 0-1.1 | 49.1 | 49.0 | +0.003 ± 0.003 |  |
| x step 37.5 um | z0, |eta| 1.1-1.8 | 105.3 | 105.5 | -0.001 ± 0.003 |  |
| x step 37.5 um | z0, |eta| 1.8-2.4 | 264.3 | 264.2 | +0.001 ± 0.004 |  |
| x step 37.5 um | z0, forced 68 % width, noise / quantized (shape effect) | – | – | ratio 1.001 [0.997, 1.005] | |
| x step 37.5 um | z0, free-running 68 % width, noise / quantized | – | – | ratio 0.998 [0.994, 1.002] | |

#### IAAA: controls (ratio = control ÷ its base quantization scenario, same tracks)

| control | base quantization scenario | d0 [µm] | d0 ratio | z0 [µm] | z0 ratio | correct cluster attached, innermost (base) |
|---|---|---|---|---|---|---|
| v3 window unchanged | 4/4/4/4, sub-area | 129.1 ± 0.6 | 1.002 [1.002, 1.003] | 228.4 ± 1.5 | 1.003 [1.003, 1.004] | 0.9498 (0.9522) |
| flagged angles unusable | 4/4/4/4, sub-area | 128.8 ± 0.6 | 1.000 [1.000, 1.001] | 227.2 ± 1.5 | 0.998 [0.998, 0.999] | 0.9528 (0.9522) |
| all clusters sent (no cap of three per sub-area) | 4/4/4/4, sub-area | 128.7 ± 0.6 | 1.000 [0.999, 1.000] | 227.4 ± 1.5 | 0.999 [0.999, 1.000] | 0.9530 (0.9522) |
| cap of three chosen at random (the first scan's rule) | 4/4/4/4, sub-area | 128.8 ± 0.6 | 1.000 [1.000, 1.001] | 227.7 ± 1.5 | 1.001 [1.000, 1.001] | 0.9513 (0.9522) |
| one global angle range | 4/4/4/4, sub-area | 129.0 ± 0.6 | 1.002 [1.000, 1.003] | 227.8 ± 1.5 | 1.001 [0.999, 1.003] | 0.9516 (0.9522) |
| v3 window unchanged | bending-angle only 6/6/0/4, sub-area | 89.4 ± 0.4 | 1.001 [1.001, 1.001] | 187.7 ± 1.6 | 1.002 [1.001, 1.003] | 0.9440 (0.9448) |
| flagged angles unusable | bending-angle only 6/6/0/4, sub-area | 89.5 ± 0.4 | 1.001 [1.001, 1.002] | 187.7 ± 1.6 | 1.002 [1.001, 1.003] | 0.9440 (0.9448) |
| all clusters sent (no cap of three per sub-area) | bending-angle only 6/6/0/4, sub-area | 89.3 ± 0.4 | 0.999 [0.999, 1.000] | 187.2 ± 1.5 | 0.999 [0.999, 1.000] | 0.9456 (0.9448) |
| cap of three chosen at random (the first scan's rule) | bending-angle only 6/6/0/4, sub-area | 89.4 ± 0.4 | 1.001 [1.000, 1.001] | 187.4 ± 1.6 | 1.000 [1.000, 1.001] | 0.9439 (0.9448) |
| one global angle range | bending-angle only 6/6/0/4, sub-area | 89.5 ± 0.4 | 1.002 [1.001, 1.003] | 187.1 ± 1.5 | 0.999 [0.997, 1.000] | 0.9446 (0.9448) |
| all clusters sent (no cap of three per sub-area) | network, float | 81.6 ± 0.4 | 1.000 [0.999, 1.000] | 183.0 ± 1.6 | 0.999 [0.999, 1.000] | 0.9445 (0.9436) |
| cap of three chosen at random (the first scan's rule) | network, float | 81.7 ± 0.5 | 1.000 [1.000, 1.001] | 183.2 ± 1.6 | 1.000 [1.000, 1.001] | 0.9427 (0.9436) |
| all clusters sent (no cap of three per sub-area) | 4/4/4/4, whole sensor | 253.1 ± 1.0 | 1.000 [1.000, 1.000] | 399.6 ± 2.6 | 1.000 [0.999, 1.000] | 0.9468 (0.9461) |
| all clusters sent (no cap of three per sub-area) | bending-angle only, float (F/F/0/F) | 81.7 ± 0.4 | 1.000 [0.999, 1.000] | 184.0 ± 1.5 | 0.999 [0.999, 1.000] | 0.9423 (0.9415) |
| no angles at all, float positions (F/F/0/0) | network, float | 82.3 ± 0.5 | 1.008 [1.005, 1.010] | 186.3 ± 1.6 | 1.017 [1.015, 1.022] | 0.9383 (0.9436) |
| 8/8/0/0 against float positions without angles | positions only, float (F/F/0/0) | 83.1 ± 0.5 | 1.010 [1.008, 1.012] | 186.5 ± 1.5 | 1.001 [0.998, 1.003] | 0.9386 (0.9383) |
| position errors scaled to the network (forecast; positions unchanged) | network, float | 82.7 ± 0.5 | 1.012 [1.011, 1.014] | 184.2 ± 1.7 | 1.006 [1.003, 1.009] | 0.9404 (0.9436) |
| position errors scaled to the network (forecast; positions unchanged) | bending-angle only, float (F/F/0/F) | 82.8 ± 0.5 | 1.013 [1.011, 1.015] | 185.2 ± 1.7 | 1.006 [1.003, 1.009] | 0.9382 (0.9415) |

#### IAAA: Gaussian noise in place of quantization (same single-hit variance), judged in RMS on forced refits

D = RMS(noise) ÷ RMS(quantized) − 1 on the clusters "unquantized, no cluster limit" accepted, residuals inside 5 × the 68 % width of "network, float"; minor if |D| > max(3 %, 3 sd). The 68 % width ratio is the expected shape effect (a uniform error has a 68 % width 1.18 × its RMS... of the added term only).

| point | quantity, cell | RMS noise [µm] | RMS quantized [µm] | D ± sd | flag |
|---|---|---|---|---|---|
| y step 150 um | d0, |eta| 0-1.1 | 93.8 | 94.0 | -0.003 ± 0.004 |  |
| y step 150 um | d0, |eta| 1.1-1.8 | 134.6 | 134.9 | -0.002 ± 0.006 |  |
| y step 150 um | d0, |eta| 1.8-2.4 | 189.5 | 189.6 | -0.001 ± 0.007 |  |
| y step 150 um | d0, forced 68 % width, noise / quantized (shape effect) | – | – | ratio 0.984 [0.979, 0.990] | |
| y step 150 um | d0, free-running 68 % width, noise / quantized | – | – | ratio 0.984 [0.979, 0.989] | |
| y step 150 um | z0, |eta| 0-1.1 | 84.4 | 84.5 | -0.001 ± 0.002 |  |
| y step 150 um | z0, |eta| 1.1-1.8 | 252.7 | 252.7 | -0.000 ± 0.003 |  |
| y step 150 um | z0, |eta| 1.8-2.4 | 607.0 | 607.2 | -0.000 ± 0.002 |  |
| y step 150 um | z0, forced 68 % width, noise / quantized (shape effect) | – | – | ratio 1.001 [0.998, 1.004] | |
| y step 150 um | z0, free-running 68 % width, noise / quantized | – | – | ratio 0.997 [0.994, 1.001] | |
| y step 37.5 um | d0, |eta| 0-1.1 | 66.6 | 66.8 | -0.002 ± 0.004 |  |
| y step 37.5 um | d0, |eta| 1.1-1.8 | 110.1 | 110.7 | -0.005 ± 0.004 |  |
| y step 37.5 um | d0, |eta| 1.8-2.4 | 156.2 | 158.3 | -0.013 ± 0.005 |  |
| y step 37.5 um | d0, forced 68 % width, noise / quantized (shape effect) | – | – | ratio 1.001 [0.997, 1.006] | |
| y step 37.5 um | d0, free-running 68 % width, noise / quantized | – | – | ratio 0.999 [0.995, 1.004] | |
| y step 37.5 um | z0, |eta| 0-1.1 | 84.5 | 84.4 | +0.001 ± 0.001 |  |
| y step 37.5 um | z0, |eta| 1.1-1.8 | 252.0 | 251.6 | +0.002 ± 0.001 |  |
| y step 37.5 um | z0, |eta| 1.8-2.4 | 605.7 | 605.7 | +0.000 ± 0.001 |  |
| y step 37.5 um | z0, forced 68 % width, noise / quantized (shape effect) | – | – | ratio 0.998 [0.996, 1.000] | |
| y step 37.5 um | z0, free-running 68 % width, noise / quantized | – | – | ratio 0.999 [0.996, 1.002] | |
| x step 150 um | d0, |eta| 0-1.1 | 61.9 | 61.9 | +0.000 ± 0.000 |  |
| x step 150 um | d0, |eta| 1.1-1.8 | 106.4 | 106.3 | +0.002 ± 0.001 |  |
| x step 150 um | d0, |eta| 1.8-2.4 | 149.4 | 148.9 | +0.003 ± 0.003 |  |
| x step 150 um | d0, forced 68 % width, noise / quantized (shape effect) | – | – | ratio 1.000 [0.998, 1.002] | |
| x step 150 um | d0, free-running 68 % width, noise / quantized | – | – | ratio 0.998 [0.995, 1.000] | |
| x step 150 um | z0, |eta| 0-1.1 | 113.4 | 114.2 | -0.007 ± 0.005 |  |
| x step 150 um | z0, |eta| 1.1-1.8 | 278.3 | 281.6 | -0.012 ± 0.006 |  |
| x step 150 um | z0, |eta| 1.8-2.4 | 720.2 | 731.4 | -0.015 ± 0.007 |  |
| x step 150 um | z0, forced 68 % width, noise / quantized (shape effect) | – | – | ratio 0.994 [0.988, 0.999] | |
| x step 150 um | z0, free-running 68 % width, noise / quantized | – | – | ratio 0.995 [0.989, 1.000] | |
| x step 37.5 um | d0, |eta| 0-1.1 | 61.9 | 61.9 | -0.000 ± 0.000 |  |
| x step 37.5 um | d0, |eta| 1.1-1.8 | 106.4 | 106.3 | +0.001 ± 0.001 |  |
| x step 37.5 um | d0, |eta| 1.8-2.4 | 148.7 | 148.9 | -0.001 ± 0.001 |  |
| x step 37.5 um | d0, forced 68 % width, noise / quantized (shape effect) | – | – | ratio 0.999 [0.998, 1.000] | |
| x step 37.5 um | d0, free-running 68 % width, noise / quantized | – | – | ratio 0.998 [0.997, 0.999] | |
| x step 37.5 um | z0, |eta| 0-1.1 | 87.1 | 87.0 | +0.001 ± 0.003 |  |
| x step 37.5 um | z0, |eta| 1.1-1.8 | 253.8 | 257.3 | -0.013 ± 0.004 |  |
| x step 37.5 um | z0, |eta| 1.8-2.4 | 614.6 | 618.2 | -0.006 ± 0.003 |  |
| x step 37.5 um | z0, forced 68 % width, noise / quantized (shape effect) | – | – | ratio 0.996 [0.991, 1.000] | |
| x step 37.5 um | z0, free-running 68 % width, noise / quantized | – | – | ratio 0.998 [0.994, 1.002] | |

## 6. b/c daughters, displaced tracks, and the |d0| separation

#### AAAA: the cap of three clusters per sub-area and the d0 of b/c daughters

Cap in this scan's quantization scenarios unless stated: three of highest pT from the bending angle. d0 68 % half-width [µm] (ratio to "unquantized, no cluster limit" with 68 % band). "Forced" = the quantization scenario's measurements on the clusters "unquantized, no cluster limit" accepted (no hit choice, no cap).

| quantization scenario | b/c daughters, pT >= 5 GeV | b/c daughters, pT 2-5 GeV | prompt, all |
|---|---|---|---|
| unquantized, no cluster limit | 15.6 (1.000 [1.000, 1.000]; forced 1.000) | 29.7 (1.000 [1.000, 1.000]; forced 1.000) | 34.6 (1.000 [1.000, 1.000]; forced 1.000) |
| unquantized, no cluster limit, size-blind | 15.8 (1.014 [1.002, 1.037]; forced 1.030) | 29.8 (1.002 [0.987, 1.018]; forced 1.004) | 35.1 (1.013 [1.011, 1.015]; forced 1.017) |
| unquantized, no cluster limit, new angle table | 15.6 (1.001 [0.998, 1.013]; forced 1.000) | 29.7 (1.000 [0.987, 1.003]; forced 1.000) | 34.6 (1.001 [0.999, 1.002]; forced 1.000) |
| network, float | 17.3 (1.109 [1.081, 1.138]; forced 1.028) | 30.6 (1.031 [1.017, 1.066]; forced 1.005) | 35.5 (1.024 [1.021, 1.026]; forced 1.017) |
| x F / y F / alpha F / beta F, cap of three chosen at random | 17.5 (1.121 [1.088, 1.154]; forced 1.028) | 30.6 (1.030 [1.016, 1.067]; forced 1.005) | 35.6 (1.029 [1.026, 1.031]; forced 1.017) |
| x F / y F / alpha F / beta F, all clusters sent | 16.4 (1.051 [1.031, 1.077]; forced 1.028) | 29.7 (1.000 [0.984, 1.018]; forced 1.005) | 35.0 (1.012 [1.009, 1.014]; forced 1.017) |
| bending-angle only, float (F/F/0/F) | 17.1 (1.098 [1.068, 1.127]; forced 1.028) | 30.4 (1.025 [1.010, 1.055]; forced 1.005) | 35.5 (1.025 [1.022, 1.027]; forced 1.017) |
| x F / y F / alpha 0 / beta F, all clusters sent | 16.0 (1.031 [1.015, 1.058]; forced 1.028) | 29.4 (0.990 [0.975, 1.006]; forced 1.005) | 35.1 (1.014 [1.010, 1.015]; forced 1.017) |
| 4/4/4/4, sub-area | 57.9 (3.722 [3.618, 3.856]; forced 3.574) | 73.2 (2.463 [2.388, 2.548]; forced 2.452) | 76.6 (2.212 [2.200, 2.224]; forced 2.214) |
| 4/4/4/4 (x 150 µm, y 150 µm), cap of three chosen at random | 58.1 (3.735 [3.634, 3.862]; forced 3.574) | 73.5 (2.476 [2.402, 2.569]; forced 2.452) | 77.0 (2.224 [2.211, 2.235]; forced 2.214) |
| 4/4/4/4 (x 150 µm, y 150 µm), all clusters sent | 56.0 (3.597 [3.500, 3.722]; forced 3.574) | 71.6 (2.411 [2.342, 2.504]; forced 2.452) | 76.0 (2.196 [2.183, 2.207]; forced 2.214) |
| bending-angle only 6/6/0/4, sub-area | 27.3 (1.756 [1.705, 1.801]; forced 1.667) | 40.1 (1.349 [1.310, 1.392]; forced 1.309) | 43.2 (1.248 [1.242, 1.253]; forced 1.241) |
| 6/6/0/4 (x 37.5 µm, y 37.5 µm), cap of three chosen at random | 27.6 (1.774 [1.734, 1.835]; forced 1.667) | 40.0 (1.346 [1.304, 1.386]; forced 1.309) | 43.4 (1.253 [1.248, 1.258]; forced 1.241) |
| 6/6/0/4 (x 37.5 µm, y 37.5 µm), all clusters sent | 26.4 (1.695 [1.654, 1.744]; forced 1.667) | 38.9 (1.309 [1.278, 1.352]; forced 1.309) | 42.8 (1.236 [1.230, 1.241]; forced 1.241) |

- network, float, all clusters sent ÷ capped, b/c daughters, pT >= 5 GeV: 0.948 [0.935, 0.967] (-3.1 sd)
- network, float, all clusters sent ÷ capped, b/c daughters, pT 2-5 GeV: 0.970 [0.944, 0.977] (-1.7 sd)
- network, float, all clusters sent ÷ capped, prompt, all: 0.988 [0.987, 0.989] (-10.7 sd)
- network, float, cap at random ÷ this scan's cap, b/c daughters, pT >= 5 GeV: 1.011 [0.996, 1.027] (+0.7 sd)
- network, float, cap at random ÷ this scan's cap, b/c daughters, pT 2-5 GeV: 1.000 [0.987, 1.012] (-0.0 sd)
- network, float, cap at random ÷ this scan's cap, prompt, all: 1.004 [1.004, 1.006] (+4.1 sd)
- bending-angle only, float (F/F/0/F), all clusters sent ÷ capped, b/c daughters, pT >= 5 GeV: 0.939 [0.927, 0.961] (-3.6 sd)
- bending-angle only, float (F/F/0/F), all clusters sent ÷ capped, b/c daughters, pT 2-5 GeV: 0.966 [0.944, 0.975] (-2.1 sd)
- bending-angle only, float (F/F/0/F), all clusters sent ÷ capped, prompt, all: 0.989 [0.988, 0.990] (-9.6 sd)
- 4/4/4/4, sub-area, all clusters sent ÷ capped, b/c daughters, pT >= 5 GeV: 0.966 [0.956, 0.979] (-2.9 sd)
- 4/4/4/4, sub-area, all clusters sent ÷ capped, b/c daughters, pT 2-5 GeV: 0.979 [0.973, 0.991] (-2.3 sd)
- 4/4/4/4, sub-area, all clusters sent ÷ capped, prompt, all: 0.992 [0.991, 0.993] (-8.6 sd)
- 4/4/4/4, sub-area, cap at random ÷ this scan's cap, b/c daughters, pT >= 5 GeV: 1.004 [0.994, 1.015] (+0.3 sd)
- 4/4/4/4, sub-area, cap at random ÷ this scan's cap, b/c daughters, pT 2-5 GeV: 1.005 [0.999, 1.017] (+0.5 sd)
- 4/4/4/4, sub-area, cap at random ÷ this scan's cap, prompt, all: 1.005 [1.004, 1.006] (+5.1 sd)
- bending-angle only 6/6/0/4, sub-area, all clusters sent ÷ capped, b/c daughters, pT >= 5 GeV: 0.965 [0.959, 0.980] (-3.3 sd)
- bending-angle only 6/6/0/4, sub-area, all clusters sent ÷ capped, b/c daughters, pT 2-5 GeV: 0.970 [0.960, 0.987] (-2.4 sd)
- bending-angle only 6/6/0/4, sub-area, all clusters sent ÷ capped, prompt, all: 0.990 [0.990, 0.992] (-9.4 sd)
- bending-angle only 6/6/0/4, sub-area, cap at random ÷ this scan's cap, b/c daughters, pT >= 5 GeV: 1.010 [1.006, 1.029] (+0.9 sd)
- bending-angle only 6/6/0/4, sub-area, cap at random ÷ this scan's cap, b/c daughters, pT 2-5 GeV: 0.998 [0.983, 1.004] (-0.2 sd)
- bending-angle only 6/6/0/4, sub-area, cap at random ÷ this scan's cap, prompt, all: 1.004 [1.003, 1.005] (+4.5 sd)

#### AAAA: b/c daughters and displaced tracks, d0 68 % half-width [µm] (ratio to "unquantized, no cluster limit" ± sd); |η| inclusive; per cell, not simultaneous

| quantization scenario | b/c daughters, pT 2-5 GeV (n = 1,380) | b/c daughters, pT >= 5 GeV (n = 2,153) | displaced inside IL1, pT 2-5 GeV (n = 2,586) | displaced inside IL1, pT >= 5 GeV (n = 317) | b/c daughters, all pT (n = 3,533) | displaced inside IL1, all pT (n = 2,903) | born beyond IL1, all pT (n = 4,577) |
|---|---|---|---|---|---|---|---|
| unquantized, no cluster limit | 29.7 (1.000 ± 0.000) | 15.6 (1.000 ± 0.000) | 35.9 (1.000 ± 0.000) | 17.0 (1.000 ± 0.000) | 20.7 (1.000 ± 0.000) | 33.3 (1.000 ± 0.000) | 1243.8 (1.000 ± 0.000) |
| unquantized, no cluster limit, size-blind | 29.8 (1.002 ± 0.017) | 15.8 (1.014 ± 0.018) | 36.5 (1.016 ± 0.013) | 16.2 (0.951 ± 0.042) | 21.4 (1.032 ± 0.016) | 34.5 (1.036 ± 0.012) | 1252.9 (1.007 ± 0.006) |
| unquantized, no cluster limit, new angle table | 29.7 (1.000 ± 0.009) | 15.6 (1.001 ± 0.009) | 36.0 (1.003 ± 0.009) | 17.8 (1.046 ± 0.024) | 20.8 (1.005 ± 0.007) | 33.5 (1.008 ± 0.009) | 1239.7 (0.997 ± 0.016) |
| network, float | 30.6 (1.031 ± 0.026) | 17.3 (1.109 ± 0.028) | 37.3 (1.038 ± 0.018) | 16.5 (0.966 ± 0.046) | 22.6 (1.093 ± 0.021) | 35.1 (1.053 ± 0.016) | 1236.4 (0.994 ± 0.020) |
| 4/4/4/4, sub-area | 73.2 (2.463 ± 0.085) | 57.9 (3.722 ± 0.124) | 77.6 (2.161 ± 0.065) | 58.1 (3.415 ± 0.382) | 62.9 (3.036 ± 0.088) | 75.9 (2.281 ± 0.069) | 1210.1 (0.973 ± 0.023) |
| 4/4/4/4, whole sensor | 171.6 (5.779 ± 0.220) | 147.0 (9.443 ± 0.315) | 192.9 (5.374 ± 0.189) | 146.5 (8.603 ± 0.678) | 159.0 (7.678 ± 0.223) | 187.7 (5.640 ± 0.178) | 1323.5 (1.064 ± 0.029) |
| bending-angle only 6/6/0/4, sub-area | 40.1 (1.349 ± 0.041) | 27.3 (1.756 ± 0.050) | 44.6 (1.242 ± 0.032) | 26.7 (1.568 ± 0.118) | 32.0 (1.544 ± 0.040) | 41.7 (1.254 ± 0.033) | 1198.8 (0.964 ± 0.021) |
| bending-angle only 6/6/0/4, whole sensor | 73.5 (2.476 ± 0.090) | 58.0 (3.727 ± 0.120) | 77.0 (2.145 ± 0.066) | 59.5 (3.492 ± 0.384) | 63.0 (3.040 ± 0.088) | 75.6 (2.272 ± 0.069) | 1173.5 (0.943 ± 0.022) |
| bending-angle only, float (F/F/0/F) | 30.4 (1.025 ± 0.024) | 17.1 (1.098 ± 0.029) | 37.4 (1.042 ± 0.018) | 16.4 (0.962 ± 0.047) | 22.6 (1.092 ± 0.020) | 35.3 (1.060 ± 0.016) | 1205.6 (0.969 ± 0.020) |
| positions only, float (F/F/0/0) | 30.8 (1.038 ± 0.024) | 16.6 (1.068 ± 0.025) | 37.3 (1.040 ± 0.018) | 16.4 (0.964 ± 0.046) | 22.4 (1.080 ± 0.021) | 35.3 (1.060 ± 0.016) | 1193.8 (0.960 ± 0.021) |
| 5/5/3/3 (x 75 µm, y 75 µm) | 51.2 (1.723 ± 0.067) | 39.1 (2.514 ± 0.076) | 57.2 (1.595 ± 0.046) | 38.3 (2.248 ± 0.180) | 43.2 (2.087 ± 0.057) | 54.7 (1.644 ± 0.044) | 1218.5 (0.980 ± 0.021) |
| 6/6/2/2 (x 37.5 µm, y 37.5 µm) | 40.0 (1.346 ± 0.040) | 27.4 (1.761 ± 0.051) | 44.6 (1.244 ± 0.031) | 26.9 (1.581 ± 0.116) | 32.0 (1.544 ± 0.040) | 42.1 (1.265 ± 0.033) | 1232.2 (0.991 ± 0.020) |
| 5/6/2/3 (x 75 µm, y 37.5 µm) | 40.0 (1.348 ± 0.041) | 27.6 (1.772 ± 0.054) | 44.2 (1.233 ± 0.031) | 28.6 (1.680 ± 0.132) | 31.9 (1.541 ± 0.040) | 42.0 (1.263 ± 0.032) | 1212.8 (0.975 ± 0.021) |
| 4/6/3/3 (x 150 µm, y 37.5 µm) | 39.8 (1.339 ± 0.040) | 27.3 (1.752 ± 0.052) | 44.2 (1.232 ± 0.033) | 27.2 (1.596 ± 0.126) | 31.4 (1.516 ± 0.039) | 41.7 (1.252 ± 0.034) | 1216.0 (0.978 ± 0.020) |
| 4/7/2/3 (x 150 µm, y 18.75 µm) | 33.1 (1.116 ± 0.035) | 20.6 (1.324 ± 0.047) | 38.1 (1.060 ± 0.022) | 20.5 (1.203 ± 0.100) | 25.6 (1.234 ± 0.032) | 35.9 (1.079 ± 0.022) | 1203.3 (0.967 ± 0.020) |
| 5/7/2/2 (x 75 µm, y 18.75 µm) | 33.1 (1.113 ± 0.035) | 20.5 (1.316 ± 0.044) | 38.0 (1.059 ± 0.023) | 21.3 (1.250 ± 0.101) | 25.7 (1.239 ± 0.033) | 35.7 (1.073 ± 0.022) | 1218.4 (0.980 ± 0.019) |
| 6/7/0/3 (x 37.5 µm, y 18.75 µm) | 33.9 (1.141 ± 0.038) | 20.4 (1.312 ± 0.045) | 38.3 (1.068 ± 0.022) | 20.1 (1.180 ± 0.101) | 25.6 (1.234 ± 0.033) | 36.1 (1.085 ± 0.022) | 1194.8 (0.961 ± 0.021) |
| bending-angle only 6/6/0/4, sub-area | 40.1 (1.349 ± 0.041) | 27.3 (1.756 ± 0.050) | 44.6 (1.242 ± 0.032) | 26.7 (1.568 ± 0.118) | 32.0 (1.544 ± 0.040) | 41.7 (1.254 ± 0.033) | 1198.8 (0.964 ± 0.021) |
| 7/7/0/2 (x 18.75 µm, y 18.75 µm) | 34.1 (1.147 ± 0.036) | 20.5 (1.315 ± 0.043) | 38.6 (1.075 ± 0.023) | 21.4 (1.254 ± 0.117) | 25.8 (1.247 ± 0.032) | 36.2 (1.088 ± 0.022) | 1209.5 (0.972 ± 0.021) |
| 8/8/0/0 (x 9.375 µm, y 9.375 µm) | 33.1 (1.116 ± 0.035) | 17.9 (1.151 ± 0.030) | 37.9 (1.055 ± 0.019) | 16.6 (0.975 ± 0.064) | 22.9 (1.106 ± 0.023) | 35.4 (1.063 ± 0.019) | 1190.4 (0.957 ± 0.021) |
| x F / y F / alpha F / beta F, all clusters sent | 29.7 (1.000 ± 0.018) | 16.4 (1.051 ± 0.023) | 36.6 (1.020 ± 0.016) | 16.2 (0.951 ± 0.043) | 21.4 (1.033 ± 0.018) | 34.7 (1.041 ± 0.015) | 1236.4 (0.994 ± 0.020) |
| 4/4/4/4 (x 150 µm, y 150 µm), all clusters sent | 71.6 (2.411 ± 0.083) | 56.0 (3.597 ± 0.118) | 77.0 (2.144 ± 0.065) | 56.8 (3.334 ± 0.371) | 61.2 (2.955 ± 0.079) | 75.4 (2.266 ± 0.068) | 1218.2 (0.979 ± 0.023) |

#### AAAA: b/c daughters and displaced tracks, z0 68 % half-width [µm] (ratio to "unquantized, no cluster limit" ± sd); |η| inclusive; per cell, not simultaneous

| quantization scenario | b/c daughters, pT 2-5 GeV (n = 1,380) | b/c daughters, pT >= 5 GeV (n = 2,153) | displaced inside IL1, pT 2-5 GeV (n = 2,586) | displaced inside IL1, pT >= 5 GeV (n = 317) | b/c daughters, all pT (n = 3,533) | displaced inside IL1, all pT (n = 2,903) | born beyond IL1, all pT (n = 4,577) |
|---|---|---|---|---|---|---|---|
| unquantized, no cluster limit | 60.9 (1.000 ± 0.000) | 36.2 (1.000 ± 0.000) | 88.3 (1.000 ± 0.000) | 37.4 (1.000 ± 0.000) | 45.5 (1.000 ± 0.000) | 81.2 (1.000 ± 0.000) | 3410.5 (1.000 ± 0.000) |
| unquantized, no cluster limit, size-blind | 59.7 (0.981 ± 0.015) | 36.1 (0.998 ± 0.013) | 87.4 (0.990 ± 0.016) | 35.7 (0.954 ± 0.037) | 45.1 (0.992 ± 0.011) | 80.2 (0.987 ± 0.014) | 3394.9 (0.995 ± 0.005) |
| unquantized, no cluster limit, new angle table | 61.0 (1.003 ± 0.012) | 36.8 (1.018 ± 0.010) | 88.2 (0.999 ± 0.011) | 37.8 (1.009 ± 0.019) | 46.0 (1.012 ± 0.008) | 81.4 (1.002 ± 0.012) | 3458.4 (1.014 ± 0.019) |
| network, float | 60.9 (1.001 ± 0.022) | 38.1 (1.053 ± 0.023) | 86.8 (0.983 ± 0.021) | 36.3 (0.971 ± 0.047) | 47.3 (1.041 ± 0.016) | 78.8 (0.970 ± 0.019) | 3362.7 (0.986 ± 0.027) |
| 4/4/4/4, sub-area | 99.4 (1.634 ± 0.073) | 78.9 (2.181 ± 0.074) | 118.0 (1.337 ± 0.048) | 75.4 (2.014 ± 0.150) | 85.5 (1.880 ± 0.054) | 112.2 (1.381 ± 0.052) | 3439.6 (1.009 ± 0.026) |
| 4/4/4/4, whole sensor | 239.7 (3.939 ± 0.185) | 197.9 (5.475 ± 0.214) | 260.8 (2.956 ± 0.117) | 182.5 (4.874 ± 0.459) | 211.6 (4.656 ± 0.137) | 251.8 (3.099 ± 0.131) | 3809.5 (1.117 ± 0.037) |
| bending-angle only 6/6/0/4, sub-area | 66.6 (1.094 ± 0.038) | 42.3 (1.169 ± 0.032) | 91.7 (1.039 ± 0.027) | 41.2 (1.102 ± 0.067) | 52.4 (1.152 ± 0.026) | 83.9 (1.033 ± 0.029) | 3066.3 (0.899 ± 0.026) |
| bending-angle only 6/6/0/4, whole sensor | 101.1 (1.662 ± 0.078) | 79.2 (2.190 ± 0.073) | 119.5 (1.354 ± 0.050) | 75.8 (2.024 ± 0.152) | 85.7 (1.886 ± 0.053) | 112.9 (1.389 ± 0.052) | 3171.3 (0.930 ± 0.030) |
| bending-angle only, float (F/F/0/F) | 61.2 (1.006 ± 0.023) | 37.7 (1.044 ± 0.022) | 89.9 (1.019 ± 0.022) | 36.4 (0.972 ± 0.047) | 47.3 (1.041 ± 0.015) | 81.6 (1.005 ± 0.020) | 3115.5 (0.913 ± 0.027) |
| positions only, float (F/F/0/0) | 61.7 (1.013 ± 0.021) | 38.4 (1.063 ± 0.022) | 88.6 (1.004 ± 0.020) | 37.2 (0.994 ± 0.044) | 47.3 (1.041 ± 0.015) | 80.7 (0.993 ± 0.018) | 3117.8 (0.914 ± 0.027) |
| 5/5/3/3 (x 75 µm, y 75 µm) | 79.3 (1.303 ± 0.048) | 54.2 (1.499 ± 0.045) | 99.1 (1.122 ± 0.032) | 44.3 (1.183 ± 0.095) | 62.6 (1.378 ± 0.032) | 92.6 (1.140 ± 0.034) | 3207.1 (0.940 ± 0.026) |
| 6/6/2/2 (x 37.5 µm, y 37.5 µm) | 66.6 (1.095 ± 0.036) | 42.9 (1.186 ± 0.033) | 91.7 (1.040 ± 0.027) | 41.5 (1.110 ± 0.071) | 53.1 (1.169 ± 0.026) | 84.4 (1.039 ± 0.028) | 3220.2 (0.944 ± 0.028) |
| 5/6/2/3 (x 75 µm, y 37.5 µm) | 76.4 (1.255 ± 0.048) | 54.7 (1.514 ± 0.046) | 100.1 (1.134 ± 0.032) | 47.8 (1.276 ± 0.083) | 61.2 (1.347 ± 0.032) | 92.6 (1.140 ± 0.033) | 3189.2 (0.935 ± 0.028) |
| 4/6/3/3 (x 150 µm, y 37.5 µm) | 99.5 (1.636 ± 0.067) | 77.1 (2.132 ± 0.074) | 121.7 (1.379 ± 0.048) | 76.3 (2.038 ± 0.137) | 84.2 (1.851 ± 0.051) | 116.3 (1.432 ± 0.053) | 3366.2 (0.987 ± 0.028) |
| 4/7/2/3 (x 150 µm, y 18.75 µm) | 96.8 (1.590 ± 0.068) | 77.8 (2.153 ± 0.069) | 122.5 (1.388 ± 0.049) | 77.5 (2.069 ± 0.137) | 84.2 (1.852 ± 0.050) | 115.7 (1.424 ± 0.054) | 3278.3 (0.961 ± 0.030) |
| 5/7/2/2 (x 75 µm, y 18.75 µm) | 77.5 (1.273 ± 0.046) | 54.4 (1.505 ± 0.042) | 100.5 (1.138 ± 0.032) | 49.0 (1.308 ± 0.088) | 61.6 (1.356 ± 0.031) | 92.1 (1.133 ± 0.034) | 3231.9 (0.948 ± 0.026) |
| 6/7/0/3 (x 37.5 µm, y 18.75 µm) | 66.1 (1.085 ± 0.033) | 42.0 (1.162 ± 0.031) | 92.6 (1.049 ± 0.030) | 42.3 (1.130 ± 0.072) | 51.3 (1.129 ± 0.022) | 83.0 (1.022 ± 0.028) | 3137.3 (0.920 ± 0.028) |
| bending-angle only 6/6/0/4, sub-area | 66.6 (1.094 ± 0.038) | 42.3 (1.169 ± 0.032) | 91.7 (1.039 ± 0.027) | 41.2 (1.102 ± 0.067) | 52.4 (1.152 ± 0.026) | 83.9 (1.033 ± 0.029) | 3066.3 (0.899 ± 0.026) |
| 7/7/0/2 (x 18.75 µm, y 18.75 µm) | 61.1 (1.003 ± 0.027) | 40.2 (1.112 ± 0.026) | 91.8 (1.041 ± 0.025) | 38.9 (1.040 ± 0.044) | 48.0 (1.056 ± 0.019) | 83.5 (1.027 ± 0.025) | 3240.5 (0.950 ± 0.026) |
| 8/8/0/0 (x 9.375 µm, y 9.375 µm) | 63.6 (1.046 ± 0.023) | 38.3 (1.060 ± 0.026) | 88.5 (1.003 ± 0.019) | 37.2 (0.993 ± 0.039) | 48.1 (1.059 ± 0.017) | 80.1 (0.986 ± 0.021) | 3107.8 (0.911 ± 0.026) |
| x F / y F / alpha F / beta F, all clusters sent | 59.3 (0.975 ± 0.018) | 35.8 (0.990 ± 0.016) | 85.9 (0.973 ± 0.020) | 35.2 (0.940 ± 0.042) | 45.2 (0.994 ± 0.014) | 78.3 (0.964 ± 0.018) | 3377.4 (0.990 ± 0.026) |
| 4/4/4/4 (x 150 µm, y 150 µm), all clusters sent | 96.5 (1.587 ± 0.069) | 75.0 (2.075 ± 0.066) | 115.8 (1.312 ± 0.045) | 74.7 (1.996 ± 0.147) | 82.1 (1.806 ± 0.049) | 110.6 (1.361 ± 0.051) | 3443.3 (1.010 ± 0.027) |

#### AAAA: secondary: separation of b/c-daughter tracks from prompt tracks (area under the curve), and prompt tails

Differences are to "unquantized, no cluster limit" with the paired bootstrap sd. The |d0| separation saturates on long-lived daughters, so it is also given for daughters with true |d0| < 200 µm.

| quantization scenario | by \|d0\| | by \|d0\|/σ(d0) | by \|d0\|, true \|d0\| < 200 µm | by \|d0\|/σ(d0), true \|d0\| < 200 µm | prompt share with \|d0 − true\| > 100 µm |
|---|---|---|---|---|---|
| unquantized, no cluster limit | 0.7925 (+0.0000 ± 0.0000) | 0.8681 (+0.0000 ± 0.0000) | 0.6970 (+0.0000 ± 0.0000) | 0.8028 (+0.0000 ± 0.0000) | 0.0909 ± 0.0011 |
| unquantized, no cluster limit, size-blind | 0.7889 (-0.0036 ± 0.0011) | 0.8648 (-0.0034 ± 0.0015) | 0.6917 (-0.0053 ± 0.0017) | 0.7977 (-0.0052 ± 0.0024) | 0.0957 ± 0.0011 |
| unquantized, no cluster limit, new angle table | 0.7911 (-0.0014 ± 0.0006) | 0.8668 (-0.0013 ± 0.0006) | 0.6950 (-0.0020 ± 0.0008) | 0.8009 (-0.0019 ± 0.0009) | 0.0915 ± 0.0011 |
| network, float | 0.7876 (-0.0049 ± 0.0015) | 0.8572 (-0.0109 ± 0.0021) | 0.6908 (-0.0063 ± 0.0023) | 0.7876 (-0.0152 ± 0.0031) | 0.0974 ± 0.0011 |
| 4/4/4/4, sub-area | 0.7329 (-0.0597 ± 0.0038) | 0.7669 (-0.1013 ± 0.0044) | 0.6047 (-0.0923 ± 0.0059) | 0.6527 (-0.1502 ± 0.0066) | 0.2076 ± 0.0015 |
| 4/4/4/4, whole sensor | 0.6332 (-0.1593 ± 0.0053) | 0.6723 (-0.1958 ± 0.0055) | 0.4927 (-0.2043 ± 0.0077) | 0.5431 (-0.2597 ± 0.0077) | 0.5773 ± 0.0019 |
| bending-angle only 6/6/0/4, sub-area | 0.7804 (-0.0122 ± 0.0028) | 0.8275 (-0.0407 ± 0.0035) | 0.6791 (-0.0179 ± 0.0044) | 0.7434 (-0.0595 ± 0.0054) | 0.1024 ± 0.0012 |
| bending-angle only 6/6/0/4, whole sensor | 0.7315 (-0.0610 ± 0.0038) | 0.7651 (-0.1031 ± 0.0044) | 0.6035 (-0.0936 ± 0.0059) | 0.6505 (-0.1524 ± 0.0066) | 0.2109 ± 0.0015 |
| bending-angle only, float (F/F/0/F) | 0.7872 (-0.0053 ± 0.0015) | 0.8565 (-0.0117 ± 0.0021) | 0.6906 (-0.0064 ± 0.0023) | 0.7873 (-0.0155 ± 0.0032) | 0.0980 ± 0.0011 |
| positions only, float (F/F/0/0) | 0.7855 (-0.0071 ± 0.0014) | 0.8557 (-0.0125 ± 0.0021) | 0.6889 (-0.0081 ± 0.0022) | 0.7863 (-0.0165 ± 0.0031) | 0.1011 ± 0.0012 |
| 5/5/3/3 (x 75 µm, y 75 µm) | 0.7605 (-0.0321 ± 0.0036) | 0.7992 (-0.0689 ± 0.0045) | 0.6471 (-0.0500 ± 0.0057) | 0.7003 (-0.1025 ± 0.0069) | 0.1244 ± 0.0014 |
| 6/6/2/2 (x 37.5 µm, y 37.5 µm) | 0.7795 (-0.0131 ± 0.0028) | 0.8272 (-0.0410 ± 0.0035) | 0.6780 (-0.0191 ± 0.0044) | 0.7435 (-0.0594 ± 0.0054) | 0.1032 ± 0.0012 |
| 5/6/2/3 (x 75 µm, y 37.5 µm) | 0.7801 (-0.0125 ± 0.0028) | 0.8274 (-0.0407 ± 0.0035) | 0.6784 (-0.0186 ± 0.0044) | 0.7440 (-0.0588 ± 0.0054) | 0.1012 ± 0.0012 |
| 4/6/3/3 (x 150 µm, y 37.5 µm) | 0.7815 (-0.0111 ± 0.0029) | 0.8286 (-0.0395 ± 0.0035) | 0.6798 (-0.0172 ± 0.0045) | 0.7447 (-0.0582 ± 0.0055) | 0.0993 ± 0.0012 |
| 4/7/2/3 (x 150 µm, y 18.75 µm) | 0.7872 (-0.0053 ± 0.0023) | 0.8459 (-0.0223 ± 0.0031) | 0.6894 (-0.0076 ± 0.0036) | 0.7714 (-0.0314 ± 0.0048) | 0.0960 ± 0.0012 |
| 5/7/2/2 (x 75 µm, y 18.75 µm) | 0.7859 (-0.0066 ± 0.0023) | 0.8452 (-0.0229 ± 0.0030) | 0.6880 (-0.0090 ± 0.0035) | 0.7704 (-0.0324 ± 0.0047) | 0.0981 ± 0.0012 |
| 6/7/0/3 (x 37.5 µm, y 18.75 µm) | 0.7848 (-0.0077 ± 0.0023) | 0.8439 (-0.0242 ± 0.0030) | 0.6861 (-0.0109 ± 0.0036) | 0.7677 (-0.0351 ± 0.0046) | 0.0991 ± 0.0012 |
| bending-angle only 6/6/0/4, sub-area | 0.7804 (-0.0122 ± 0.0028) | 0.8275 (-0.0407 ± 0.0035) | 0.6791 (-0.0179 ± 0.0044) | 0.7434 (-0.0595 ± 0.0054) | 0.1024 ± 0.0012 |
| 7/7/0/2 (x 18.75 µm, y 18.75 µm) | 0.7840 (-0.0086 ± 0.0022) | 0.8438 (-0.0244 ± 0.0030) | 0.6854 (-0.0116 ± 0.0035) | 0.7679 (-0.0349 ± 0.0046) | 0.1006 ± 0.0012 |
| 8/8/0/0 (x 9.375 µm, y 9.375 µm) | 0.7833 (-0.0092 ± 0.0018) | 0.8492 (-0.0189 ± 0.0023) | 0.6853 (-0.0117 ± 0.0028) | 0.7763 (-0.0266 ± 0.0035) | 0.1011 ± 0.0012 |
| x F / y F / alpha F / beta F, all clusters sent | 0.7881 (-0.0045 ± 0.0014) | 0.8636 (-0.0045 ± 0.0018) | 0.6913 (-0.0057 ± 0.0021) | 0.7967 (-0.0061 ± 0.0028) | 0.0956 ± 0.0011 |
| 4/4/4/4 (x 150 µm, y 150 µm), all clusters sent | 0.7329 (-0.0596 ± 0.0038) | 0.7702 (-0.0980 ± 0.0044) | 0.6035 (-0.0935 ± 0.0059) | 0.6562 (-0.1467 ± 0.0067) | 0.2042 ± 0.0016 |

#### AAAI: the cap of three clusters per sub-area and the d0 of b/c daughters

Cap in this scan's quantization scenarios unless stated: three of highest pT from the bending angle. d0 68 % half-width [µm] (ratio to "unquantized, no cluster limit" with 68 % band). "Forced" = the quantization scenario's measurements on the clusters "unquantized, no cluster limit" accepted (no hit choice, no cap).

| quantization scenario | b/c daughters, pT >= 5 GeV | b/c daughters, pT 2-5 GeV | prompt, all |
|---|---|---|---|
| unquantized, no cluster limit | 15.8 (1.000 [1.000, 1.000]; forced 1.000) | 29.8 (1.000 [1.000, 1.000]; forced 1.000) | 34.6 (1.000 [1.000, 1.000]; forced 1.000) |
| unquantized, no cluster limit, size-blind | 16.2 (1.025 [1.014, 1.052]; forced 1.022) | 29.9 (1.003 [0.985, 1.021]; forced 1.013) | 35.2 (1.016 [1.014, 1.018]; forced 1.018) |
| unquantized, no cluster limit, new angle table | 15.8 (1.000 [0.992, 1.007]; forced 1.000) | 29.8 (0.998 [0.985, 1.001]; forced 1.002) | 34.6 (1.000 [0.999, 1.001]; forced 1.000) |
| network, float | 17.6 (1.116 [1.086, 1.142]; forced 1.022) | 30.8 (1.031 [1.011, 1.065]; forced 1.013) | 35.6 (1.027 [1.024, 1.029]; forced 1.018) |
| x F / y F / alpha F / beta F, cap of three chosen at random | 17.5 (1.109 [1.076, 1.134]; forced 1.022) | 31.3 (1.050 [1.016, 1.069]; forced 1.013) | 35.7 (1.030 [1.028, 1.033]; forced 1.018) |
| x F / y F / alpha F / beta F, all clusters sent | 16.5 (1.043 [1.024, 1.069]; forced 1.022) | 29.7 (0.995 [0.974, 1.015]; forced 1.013) | 35.1 (1.014 [1.011, 1.016]; forced 1.018) |
| bending-angle only, float (F/F/0/F) | 17.3 (1.098 [1.064, 1.128]; forced 1.022) | 30.8 (1.031 [1.015, 1.068]; forced 1.013) | 35.7 (1.030 [1.027, 1.032]; forced 1.018) |
| x F / y F / alpha 0 / beta F, all clusters sent | 16.1 (1.019 [1.008, 1.045]; forced 1.022) | 29.7 (0.996 [0.975, 1.015]; forced 1.013) | 35.2 (1.017 [1.015, 1.020]; forced 1.018) |
| 4/4/4/4, sub-area | 58.2 (3.691 [3.594, 3.808]; forced 3.569) | 74.1 (2.482 [2.390, 2.572]; forced 2.436) | 78.3 (2.260 [2.247, 2.271]; forced 2.244) |
| 4/4/4/4 (x 150 µm, y 150 µm), cap of three chosen at random | 58.8 (3.728 [3.627, 3.848]; forced 3.569) | 74.1 (2.482 [2.392, 2.573]; forced 2.436) | 78.6 (2.270 [2.258, 2.282]; forced 2.244) |
| 4/4/4/4 (x 150 µm, y 150 µm), all clusters sent | 56.9 (3.607 [3.496, 3.712]; forced 3.569) | 72.3 (2.422 [2.340, 2.503]; forced 2.436) | 77.6 (2.242 [2.230, 2.254]; forced 2.244) |
| bending-angle only 6/6/0/4, sub-area | 27.5 (1.742 [1.697, 1.790]; forced 1.674) | 40.3 (1.350 [1.299, 1.389]; forced 1.318) | 43.6 (1.258 [1.253, 1.265]; forced 1.244) |
| 6/6/0/4 (x 37.5 µm, y 37.5 µm), cap of three chosen at random | 27.6 (1.746 [1.703, 1.804]; forced 1.674) | 40.1 (1.344 [1.290, 1.385]; forced 1.318) | 43.9 (1.266 [1.260, 1.272]; forced 1.244) |
| 6/6/0/4 (x 37.5 µm, y 37.5 µm), all clusters sent | 26.4 (1.674 [1.635, 1.719]; forced 1.674) | 38.7 (1.295 [1.259, 1.340]; forced 1.318) | 43.1 (1.244 [1.239, 1.250]; forced 1.244) |

- network, float, all clusters sent ÷ capped, b/c daughters, pT >= 5 GeV: 0.935 [0.921, 0.957] (-3.7 sd)
- network, float, all clusters sent ÷ capped, b/c daughters, pT 2-5 GeV: 0.965 [0.942, 0.975] (-2.1 sd)
- network, float, all clusters sent ÷ capped, prompt, all: 0.987 [0.986, 0.989] (-10.3 sd)
- network, float, cap at random ÷ this scan's cap, b/c daughters, pT >= 5 GeV: 0.994 [0.976, 1.006] (-0.4 sd)
- network, float, cap at random ÷ this scan's cap, b/c daughters, pT 2-5 GeV: 1.018 [0.992, 1.021] (+1.1 sd)
- network, float, cap at random ÷ this scan's cap, prompt, all: 1.004 [1.003, 1.005] (+3.2 sd)
- bending-angle only, float (F/F/0/F), all clusters sent ÷ capped, b/c daughters, pT >= 5 GeV: 0.927 [0.916, 0.957] (-3.7 sd)
- bending-angle only, float (F/F/0/F), all clusters sent ÷ capped, b/c daughters, pT 2-5 GeV: 0.966 [0.938, 0.974] (-2.0 sd)
- bending-angle only, float (F/F/0/F), all clusters sent ÷ capped, prompt, all: 0.988 [0.987, 0.989] (-11.2 sd)
- 4/4/4/4, sub-area, all clusters sent ÷ capped, b/c daughters, pT >= 5 GeV: 0.977 [0.963, 0.983] (-2.4 sd)
- 4/4/4/4, sub-area, all clusters sent ÷ capped, b/c daughters, pT 2-5 GeV: 0.976 [0.966, 0.988] (-2.2 sd)
- 4/4/4/4, sub-area, all clusters sent ÷ capped, prompt, all: 0.992 [0.991, 0.993] (-9.0 sd)
- 4/4/4/4, sub-area, cap at random ÷ this scan's cap, b/c daughters, pT >= 5 GeV: 1.010 [1.000, 1.019] (+1.0 sd)
- 4/4/4/4, sub-area, cap at random ÷ this scan's cap, b/c daughters, pT 2-5 GeV: 1.000 [0.989, 1.012] (+0.0 sd)
- 4/4/4/4, sub-area, cap at random ÷ this scan's cap, prompt, all: 1.004 [1.004, 1.006] (+4.4 sd)
- bending-angle only 6/6/0/4, sub-area, all clusters sent ÷ capped, b/c daughters, pT >= 5 GeV: 0.961 [0.951, 0.974] (-3.4 sd)
- bending-angle only 6/6/0/4, sub-area, all clusters sent ÷ capped, b/c daughters, pT 2-5 GeV: 0.960 [0.953, 0.980] (-3.1 sd)
- bending-angle only 6/6/0/4, sub-area, all clusters sent ÷ capped, prompt, all: 0.989 [0.988, 0.990] (-10.9 sd)
- bending-angle only 6/6/0/4, sub-area, cap at random ÷ this scan's cap, b/c daughters, pT >= 5 GeV: 1.002 [0.994, 1.015] (+0.2 sd)
- bending-angle only 6/6/0/4, sub-area, cap at random ÷ this scan's cap, b/c daughters, pT 2-5 GeV: 0.995 [0.984, 1.006] (-0.4 sd)
- bending-angle only 6/6/0/4, sub-area, cap at random ÷ this scan's cap, prompt, all: 1.006 [1.004, 1.007] (+5.4 sd)

#### AAAI: b/c daughters and displaced tracks, d0 68 % half-width [µm] (ratio to "unquantized, no cluster limit" ± sd); |η| inclusive; per cell, not simultaneous

| quantization scenario | b/c daughters, pT 2-5 GeV (n = 1,380) | b/c daughters, pT >= 5 GeV (n = 2,153) | displaced inside IL1, pT 2-5 GeV (n = 2,586) | displaced inside IL1, pT >= 5 GeV (n = 317) | b/c daughters, all pT (n = 3,533) | displaced inside IL1, all pT (n = 2,903) | born beyond IL1, all pT (n = 4,577) |
|---|---|---|---|---|---|---|---|
| unquantized, no cluster limit | 29.8 (1.000 ± 0.000) | 15.8 (1.000 ± 0.000) | 36.4 (1.000 ± 0.000) | 16.6 (1.000 ± 0.000) | 20.8 (1.000 ± 0.000) | 34.2 (1.000 ± 0.000) | 1352.2 (1.000 ± 0.000) |
| unquantized, no cluster limit, size-blind | 29.9 (1.003 ± 0.019) | 16.2 (1.025 ± 0.019) | 37.0 (1.015 ± 0.010) | 16.2 (0.979 ± 0.040) | 21.7 (1.045 ± 0.016) | 35.0 (1.023 ± 0.011) | 1353.6 (1.001 ± 0.005) |
| unquantized, no cluster limit, new angle table | 29.8 (0.998 ± 0.010) | 15.8 (1.000 ± 0.008) | 36.8 (1.010 ± 0.009) | 17.2 (1.040 ± 0.033) | 20.9 (1.006 ± 0.007) | 34.6 (1.011 ± 0.008) | 1351.5 (0.999 ± 0.013) |
| network, float | 30.8 (1.031 ± 0.026) | 17.6 (1.116 ± 0.029) | 37.5 (1.029 ± 0.017) | 16.3 (0.982 ± 0.045) | 22.6 (1.089 ± 0.022) | 35.4 (1.035 ± 0.017) | 1368.7 (1.012 ± 0.019) |
| 4/4/4/4, sub-area | 74.1 (2.482 ± 0.096) | 58.2 (3.691 ± 0.109) | 78.9 (2.168 ± 0.063) | 65.0 (3.925 ± 0.364) | 64.5 (3.105 ± 0.097) | 77.5 (2.266 ± 0.063) | 1363.4 (1.008 ± 0.023) |
| 4/4/4/4, whole sensor | 179.3 (6.009 ± 0.230) | 149.3 (9.462 ± 0.343) | 197.2 (5.418 ± 0.172) | 151.9 (9.173 ± 0.764) | 163.9 (7.885 ± 0.248) | 192.6 (5.631 ± 0.166) | 1429.4 (1.057 ± 0.029) |
| bending-angle only 6/6/0/4, sub-area | 40.3 (1.350 ± 0.044) | 27.5 (1.742 ± 0.048) | 44.8 (1.231 ± 0.030) | 27.4 (1.654 ± 0.151) | 32.5 (1.566 ± 0.043) | 42.3 (1.237 ± 0.032) | 1327.5 (0.982 ± 0.022) |
| bending-angle only 6/6/0/4, whole sensor | 75.5 (2.530 ± 0.101) | 58.2 (3.689 ± 0.110) | 78.5 (2.156 ± 0.065) | 65.4 (3.953 ± 0.366) | 65.0 (3.127 ± 0.096) | 77.0 (2.250 ± 0.064) | 1312.5 (0.971 ± 0.024) |
| bending-angle only, float (F/F/0/F) | 30.8 (1.031 ± 0.026) | 17.3 (1.098 ± 0.031) | 37.6 (1.032 ± 0.017) | 16.2 (0.977 ± 0.044) | 22.6 (1.088 ± 0.022) | 35.4 (1.036 ± 0.016) | 1320.5 (0.977 ± 0.021) |
| positions only, float (F/F/0/0) | 31.3 (1.049 ± 0.027) | 17.0 (1.080 ± 0.030) | 37.1 (1.020 ± 0.015) | 16.5 (0.999 ± 0.048) | 22.5 (1.084 ± 0.022) | 35.4 (1.036 ± 0.015) | 1296.4 (0.959 ± 0.021) |
| 5/5/3/3 (x 75 µm, y 75 µm) | 52.4 (1.754 ± 0.064) | 40.1 (2.540 ± 0.074) | 57.3 (1.575 ± 0.044) | 38.8 (2.345 ± 0.185) | 44.3 (2.133 ± 0.060) | 55.0 (1.609 ± 0.044) | 1300.6 (0.962 ± 0.019) |
| 6/6/2/2 (x 37.5 µm, y 37.5 µm) | 40.8 (1.366 ± 0.043) | 27.7 (1.757 ± 0.049) | 44.9 (1.233 ± 0.029) | 27.3 (1.648 ± 0.138) | 32.5 (1.566 ± 0.042) | 42.7 (1.250 ± 0.032) | 1345.2 (0.995 ± 0.018) |
| 5/6/2/3 (x 75 µm, y 37.5 µm) | 40.2 (1.346 ± 0.044) | 27.6 (1.750 ± 0.052) | 44.6 (1.225 ± 0.028) | 28.3 (1.711 ± 0.145) | 32.5 (1.564 ± 0.041) | 42.8 (1.251 ± 0.030) | 1295.5 (0.958 ± 0.021) |
| 4/6/3/3 (x 150 µm, y 37.5 µm) | 40.0 (1.340 ± 0.044) | 27.6 (1.747 ± 0.050) | 44.7 (1.227 ± 0.030) | 28.6 (1.728 ± 0.153) | 31.9 (1.535 ± 0.043) | 42.7 (1.247 ± 0.029) | 1295.5 (0.958 ± 0.020) |
| 4/7/2/3 (x 150 µm, y 18.75 µm) | 32.8 (1.098 ± 0.035) | 20.7 (1.313 ± 0.042) | 38.9 (1.069 ± 0.022) | 20.8 (1.259 ± 0.083) | 25.5 (1.226 ± 0.033) | 36.8 (1.077 ± 0.023) | 1318.5 (0.975 ± 0.020) |
| 5/7/2/2 (x 75 µm, y 18.75 µm) | 33.8 (1.131 ± 0.039) | 21.0 (1.328 ± 0.043) | 38.2 (1.049 ± 0.022) | 21.2 (1.282 ± 0.090) | 25.9 (1.245 ± 0.032) | 36.4 (1.063 ± 0.021) | 1336.5 (0.988 ± 0.019) |
| 6/7/0/3 (x 37.5 µm, y 18.75 µm) | 34.2 (1.146 ± 0.040) | 20.7 (1.311 ± 0.039) | 38.5 (1.059 ± 0.021) | 20.4 (1.233 ± 0.084) | 25.7 (1.236 ± 0.032) | 36.4 (1.063 ± 0.022) | 1307.4 (0.967 ± 0.020) |
| bending-angle only 6/6/0/4, sub-area | 40.3 (1.350 ± 0.044) | 27.5 (1.742 ± 0.048) | 44.8 (1.231 ± 0.030) | 27.4 (1.654 ± 0.151) | 32.5 (1.566 ± 0.043) | 42.3 (1.237 ± 0.032) | 1327.5 (0.982 ± 0.022) |
| 7/7/0/2 (x 18.75 µm, y 18.75 µm) | 33.9 (1.136 ± 0.037) | 20.8 (1.320 ± 0.041) | 38.7 (1.063 ± 0.022) | 21.6 (1.303 ± 0.095) | 25.7 (1.239 ± 0.032) | 36.5 (1.067 ± 0.021) | 1327.2 (0.982 ± 0.023) |
| 8/8/0/0 (x 9.375 µm, y 9.375 µm) | 32.7 (1.095 ± 0.034) | 18.4 (1.163 ± 0.034) | 38.1 (1.045 ± 0.017) | 17.4 (1.053 ± 0.074) | 23.2 (1.116 ± 0.025) | 35.9 (1.048 ± 0.020) | 1295.6 (0.958 ± 0.021) |
| x F / y F / alpha F / beta F, all clusters sent | 29.7 (0.995 ± 0.021) | 16.5 (1.043 ± 0.022) | 36.8 (1.010 ± 0.016) | 16.0 (0.969 ± 0.042) | 21.6 (1.040 ± 0.017) | 34.8 (1.017 ± 0.017) | 1357.3 (1.004 ± 0.018) |
| 4/4/4/4 (x 150 µm, y 150 µm), all clusters sent | 72.3 (2.422 ± 0.088) | 56.9 (3.607 ± 0.108) | 78.8 (2.165 ± 0.061) | 61.6 (3.723 ± 0.360) | 62.6 (3.013 ± 0.092) | 77.2 (2.256 ± 0.062) | 1364.2 (1.009 ± 0.022) |

#### AAAI: b/c daughters and displaced tracks, z0 68 % half-width [µm] (ratio to "unquantized, no cluster limit" ± sd); |η| inclusive; per cell, not simultaneous

| quantization scenario | b/c daughters, pT 2-5 GeV (n = 1,380) | b/c daughters, pT >= 5 GeV (n = 2,153) | displaced inside IL1, pT 2-5 GeV (n = 2,586) | displaced inside IL1, pT >= 5 GeV (n = 317) | b/c daughters, all pT (n = 3,533) | displaced inside IL1, all pT (n = 2,903) | born beyond IL1, all pT (n = 4,577) |
|---|---|---|---|---|---|---|---|
| unquantized, no cluster limit | 63.2 (1.000 ± 0.000) | 40.2 (1.000 ± 0.000) | 89.1 (1.000 ± 0.000) | 40.6 (1.000 ± 0.000) | 48.5 (1.000 ± 0.000) | 82.7 (1.000 ± 0.000) | 3718.1 (1.000 ± 0.000) |
| unquantized, no cluster limit, size-blind | 61.9 (0.980 ± 0.014) | 40.0 (0.994 ± 0.011) | 91.0 (1.021 ± 0.017) | 40.7 (1.002 ± 0.032) | 47.9 (0.986 ± 0.011) | 81.8 (0.989 ± 0.015) | 3718.0 (1.000 ± 0.005) |
| unquantized, no cluster limit, new angle table | 63.4 (1.004 ± 0.011) | 40.7 (1.011 ± 0.012) | 89.9 (1.009 ± 0.012) | 39.7 (0.978 ± 0.021) | 49.2 (1.014 ± 0.009) | 82.9 (1.002 ± 0.011) | 3743.5 (1.007 ± 0.019) |
| network, float | 63.7 (1.008 ± 0.023) | 41.8 (1.039 ± 0.020) | 89.7 (1.006 ± 0.022) | 41.2 (1.013 ± 0.043) | 50.9 (1.048 ± 0.017) | 82.4 (0.996 ± 0.019) | 3761.5 (1.012 ± 0.025) |
| 4/4/4/4, sub-area | 105.7 (1.673 ± 0.076) | 82.8 (2.057 ± 0.055) | 124.3 (1.395 ± 0.050) | 79.9 (1.967 ± 0.134) | 89.2 (1.838 ± 0.051) | 116.7 (1.411 ± 0.050) | 3810.5 (1.025 ± 0.028) |
| 4/4/4/4, whole sensor | 249.3 (3.945 ± 0.170) | 202.9 (5.041 ± 0.174) | 259.8 (2.916 ± 0.122) | 189.3 (4.657 ± 0.429) | 215.5 (4.439 ± 0.125) | 249.0 (3.010 ± 0.126) | 4115.7 (1.107 ± 0.036) |
| bending-angle only 6/6/0/4, sub-area | 70.2 (1.112 ± 0.038) | 47.5 (1.181 ± 0.029) | 93.9 (1.053 ± 0.028) | 47.1 (1.159 ± 0.058) | 56.1 (1.156 ± 0.024) | 87.9 (1.063 ± 0.028) | 3544.2 (0.953 ± 0.028) |
| bending-angle only 6/6/0/4, whole sensor | 107.5 (1.701 ± 0.074) | 82.7 (2.055 ± 0.055) | 124.7 (1.399 ± 0.051) | 81.7 (2.010 ± 0.138) | 89.3 (1.840 ± 0.051) | 117.0 (1.414 ± 0.051) | 3641.8 (0.979 ± 0.027) |
| bending-angle only, float (F/F/0/F) | 65.1 (1.030 ± 0.023) | 42.2 (1.047 ± 0.021) | 91.9 (1.031 ± 0.020) | 40.7 (1.002 ± 0.042) | 51.1 (1.053 ± 0.017) | 84.2 (1.017 ± 0.019) | 3583.1 (0.964 ± 0.026) |
| positions only, float (F/F/0/0) | 65.1 (1.030 ± 0.021) | 42.3 (1.051 ± 0.019) | 91.7 (1.030 ± 0.020) | 41.3 (1.016 ± 0.034) | 51.2 (1.054 ± 0.016) | 83.7 (1.011 ± 0.020) | 3420.1 (0.920 ± 0.023) |
| 5/5/3/3 (x 75 µm, y 75 µm) | 79.5 (1.258 ± 0.048) | 59.3 (1.474 ± 0.040) | 100.7 (1.130 ± 0.031) | 56.2 (1.384 ± 0.100) | 67.5 (1.390 ± 0.037) | 94.7 (1.145 ± 0.032) | 3525.1 (0.948 ± 0.025) |
| 6/6/2/2 (x 37.5 µm, y 37.5 µm) | 70.2 (1.111 ± 0.038) | 47.9 (1.190 ± 0.029) | 94.1 (1.056 ± 0.029) | 47.2 (1.162 ± 0.061) | 56.3 (1.160 ± 0.024) | 87.1 (1.053 ± 0.028) | 3531.8 (0.950 ± 0.025) |
| 5/6/2/3 (x 75 µm, y 37.5 µm) | 79.5 (1.259 ± 0.046) | 59.9 (1.489 ± 0.037) | 101.4 (1.138 ± 0.032) | 56.6 (1.392 ± 0.081) | 66.6 (1.371 ± 0.033) | 94.8 (1.146 ± 0.032) | 3489.7 (0.939 ± 0.027) |
| 4/6/3/3 (x 150 µm, y 37.5 µm) | 106.9 (1.692 ± 0.065) | 82.2 (2.044 ± 0.054) | 126.5 (1.419 ± 0.051) | 81.2 (1.997 ± 0.123) | 90.1 (1.855 ± 0.053) | 120.2 (1.453 ± 0.051) | 3578.4 (0.962 ± 0.026) |
| 4/7/2/3 (x 150 µm, y 18.75 µm) | 102.8 (1.627 ± 0.077) | 81.6 (2.028 ± 0.052) | 126.9 (1.424 ± 0.051) | 78.7 (1.937 ± 0.120) | 88.9 (1.831 ± 0.049) | 118.8 (1.436 ± 0.053) | 3523.2 (0.948 ± 0.027) |
| 5/7/2/2 (x 75 µm, y 18.75 µm) | 79.7 (1.262 ± 0.046) | 59.5 (1.479 ± 0.038) | 102.6 (1.152 ± 0.032) | 56.4 (1.387 ± 0.089) | 65.5 (1.348 ± 0.032) | 95.4 (1.153 ± 0.032) | 3489.7 (0.939 ± 0.025) |
| 6/7/0/3 (x 37.5 µm, y 18.75 µm) | 68.1 (1.078 ± 0.038) | 46.8 (1.163 ± 0.032) | 94.7 (1.063 ± 0.026) | 47.1 (1.159 ± 0.065) | 56.2 (1.157 ± 0.022) | 86.7 (1.047 ± 0.028) | 3542.7 (0.953 ± 0.027) |
| bending-angle only 6/6/0/4, sub-area | 70.2 (1.112 ± 0.038) | 47.5 (1.181 ± 0.029) | 93.9 (1.053 ± 0.028) | 47.1 (1.159 ± 0.058) | 56.1 (1.156 ± 0.024) | 87.9 (1.063 ± 0.028) | 3544.2 (0.953 ± 0.028) |
| 7/7/0/2 (x 18.75 µm, y 18.75 µm) | 64.9 (1.027 ± 0.026) | 44.0 (1.094 ± 0.024) | 95.8 (1.075 ± 0.026) | 42.9 (1.056 ± 0.045) | 52.2 (1.075 ± 0.019) | 86.7 (1.048 ± 0.026) | 3513.8 (0.945 ± 0.024) |
| 8/8/0/0 (x 9.375 µm, y 9.375 µm) | 66.5 (1.053 ± 0.025) | 42.8 (1.063 ± 0.020) | 90.4 (1.014 ± 0.021) | 41.1 (1.011 ± 0.043) | 51.2 (1.056 ± 0.016) | 83.7 (1.011 ± 0.022) | 3439.8 (0.925 ± 0.023) |
| x F / y F / alpha F / beta F, all clusters sent | 61.8 (0.978 ± 0.019) | 39.7 (0.986 ± 0.014) | 87.5 (0.982 ± 0.020) | 39.9 (0.983 ± 0.041) | 47.9 (0.988 ± 0.013) | 80.6 (0.974 ± 0.018) | 3772.5 (1.015 ± 0.025) |
| 4/4/4/4 (x 150 µm, y 150 µm), all clusters sent | 101.5 (1.606 ± 0.074) | 78.7 (1.955 ± 0.049) | 121.6 (1.365 ± 0.049) | 79.2 (1.948 ± 0.130) | 84.9 (1.749 ± 0.043) | 114.5 (1.384 ± 0.048) | 3813.9 (1.026 ± 0.028) |

#### AAAI: secondary: separation of b/c-daughter tracks from prompt tracks (area under the curve), and prompt tails

Differences are to "unquantized, no cluster limit" with the paired bootstrap sd. The |d0| separation saturates on long-lived daughters, so it is also given for daughters with true |d0| < 200 µm.

| quantization scenario | by \|d0\| | by \|d0\|/σ(d0) | by \|d0\|, true \|d0\| < 200 µm | by \|d0\|/σ(d0), true \|d0\| < 200 µm | prompt share with \|d0 − true\| > 100 µm |
|---|---|---|---|---|---|
| unquantized, no cluster limit | 0.7894 (+0.0000 ± 0.0000) | 0.8641 (+0.0000 ± 0.0000) | 0.6934 (+0.0000 ± 0.0000) | 0.7972 (+0.0000 ± 0.0000) | 0.0929 ± 0.0012 |
| unquantized, no cluster limit, size-blind | 0.7869 (-0.0024 ± 0.0011) | 0.8630 (-0.0011 ± 0.0014) | 0.6897 (-0.0037 ± 0.0018) | 0.7951 (-0.0021 ± 0.0022) | 0.0978 ± 0.0012 |
| unquantized, no cluster limit, new angle table | 0.7894 (+0.0001 ± 0.0007) | 0.8636 (-0.0005 ± 0.0007) | 0.6935 (+0.0001 ± 0.0010) | 0.7963 (-0.0009 ± 0.0010) | 0.0932 ± 0.0011 |
| network, float | 0.7880 (-0.0014 ± 0.0017) | 0.8573 (-0.0068 ± 0.0021) | 0.6928 (-0.0006 ± 0.0025) | 0.7886 (-0.0086 ± 0.0031) | 0.0993 ± 0.0012 |
| 4/4/4/4, sub-area | 0.7302 (-0.0592 ± 0.0040) | 0.7655 (-0.0987 ± 0.0046) | 0.6030 (-0.0904 ± 0.0062) | 0.6525 (-0.1448 ± 0.0069) | 0.2146 ± 0.0015 |
| 4/4/4/4, whole sensor | 0.6334 (-0.1560 ± 0.0053) | 0.6717 (-0.1924 ± 0.0056) | 0.4960 (-0.1974 ± 0.0076) | 0.5451 (-0.2522 ± 0.0077) | 0.5818 ± 0.0019 |
| bending-angle only 6/6/0/4, sub-area | 0.7784 (-0.0110 ± 0.0029) | 0.8257 (-0.0384 ± 0.0035) | 0.6777 (-0.0156 ± 0.0045) | 0.7415 (-0.0557 ± 0.0055) | 0.1065 ± 0.0012 |
| bending-angle only 6/6/0/4, whole sensor | 0.7283 (-0.0611 ± 0.0040) | 0.7631 (-0.1010 ± 0.0046) | 0.6009 (-0.0925 ± 0.0062) | 0.6495 (-0.1478 ± 0.0069) | 0.2184 ± 0.0015 |
| bending-angle only, float (F/F/0/F) | 0.7864 (-0.0029 ± 0.0016) | 0.8555 (-0.0086 ± 0.0022) | 0.6911 (-0.0023 ± 0.0025) | 0.7867 (-0.0105 ± 0.0032) | 0.1014 ± 0.0012 |
| positions only, float (F/F/0/0) | 0.7828 (-0.0065 ± 0.0015) | 0.8533 (-0.0108 ± 0.0020) | 0.6867 (-0.0067 ± 0.0024) | 0.7831 (-0.0141 ± 0.0030) | 0.1055 ± 0.0012 |
| 5/5/3/3 (x 75 µm, y 75 µm) | 0.7581 (-0.0313 ± 0.0036) | 0.7970 (-0.0671 ± 0.0044) | 0.6447 (-0.0487 ± 0.0056) | 0.6974 (-0.0999 ± 0.0068) | 0.1279 ± 0.0014 |
| 6/6/2/2 (x 37.5 µm, y 37.5 µm) | 0.7784 (-0.0110 ± 0.0029) | 0.8257 (-0.0385 ± 0.0035) | 0.6779 (-0.0155 ± 0.0046) | 0.7420 (-0.0553 ± 0.0055) | 0.1059 ± 0.0012 |
| 5/6/2/3 (x 75 µm, y 37.5 µm) | 0.7791 (-0.0103 ± 0.0029) | 0.8264 (-0.0377 ± 0.0035) | 0.6784 (-0.0149 ± 0.0046) | 0.7430 (-0.0542 ± 0.0054) | 0.1048 ± 0.0012 |
| 4/6/3/3 (x 150 µm, y 37.5 µm) | 0.7806 (-0.0088 ± 0.0029) | 0.8275 (-0.0367 ± 0.0036) | 0.6799 (-0.0135 ± 0.0046) | 0.7434 (-0.0538 ± 0.0055) | 0.1029 ± 0.0012 |
| 4/7/2/3 (x 150 µm, y 18.75 µm) | 0.7845 (-0.0049 ± 0.0024) | 0.8439 (-0.0202 ± 0.0031) | 0.6868 (-0.0066 ± 0.0037) | 0.7688 (-0.0284 ± 0.0048) | 0.0995 ± 0.0012 |
| 5/7/2/2 (x 75 µm, y 18.75 µm) | 0.7832 (-0.0062 ± 0.0023) | 0.8429 (-0.0212 ± 0.0031) | 0.6851 (-0.0083 ± 0.0036) | 0.7672 (-0.0301 ± 0.0048) | 0.1008 ± 0.0012 |
| 6/7/0/3 (x 37.5 µm, y 18.75 µm) | 0.7826 (-0.0068 ± 0.0023) | 0.8425 (-0.0216 ± 0.0031) | 0.6846 (-0.0088 ± 0.0036) | 0.7663 (-0.0309 ± 0.0047) | 0.1029 ± 0.0012 |
| bending-angle only 6/6/0/4, sub-area | 0.7784 (-0.0110 ± 0.0029) | 0.8257 (-0.0384 ± 0.0035) | 0.6777 (-0.0156 ± 0.0045) | 0.7415 (-0.0557 ± 0.0055) | 0.1065 ± 0.0012 |
| 7/7/0/2 (x 18.75 µm, y 18.75 µm) | 0.7801 (-0.0093 ± 0.0022) | 0.8404 (-0.0237 ± 0.0030) | 0.6813 (-0.0121 ± 0.0034) | 0.7631 (-0.0341 ± 0.0046) | 0.1045 ± 0.0012 |
| 8/8/0/0 (x 9.375 µm, y 9.375 µm) | 0.7807 (-0.0087 ± 0.0019) | 0.8474 (-0.0167 ± 0.0023) | 0.6831 (-0.0103 ± 0.0030) | 0.7739 (-0.0233 ± 0.0036) | 0.1054 ± 0.0012 |
| x F / y F / alpha F / beta F, all clusters sent | 0.7877 (-0.0016 ± 0.0015) | 0.8630 (-0.0011 ± 0.0017) | 0.6921 (-0.0013 ± 0.0023) | 0.7964 (-0.0008 ± 0.0027) | 0.0974 ± 0.0012 |
| 4/4/4/4 (x 150 µm, y 150 µm), all clusters sent | 0.7296 (-0.0598 ± 0.0039) | 0.7683 (-0.0959 ± 0.0046) | 0.6003 (-0.0931 ± 0.0061) | 0.6545 (-0.1428 ± 0.0069) | 0.2108 ± 0.0015 |

#### IAAA: the cap of three clusters per sub-area and the d0 of b/c daughters

Cap in this scan's quantization scenarios unless stated: three of highest pT from the bending angle. d0 68 % half-width [µm] (ratio to "unquantized, no cluster limit" with 68 % band). "Forced" = the quantization scenario's measurements on the clusters "unquantized, no cluster limit" accepted (no hit choice, no cap).

| quantization scenario | b/c daughters, pT >= 5 GeV | b/c daughters, pT 2-5 GeV | prompt, all |
|---|---|---|---|
| unquantized, no cluster limit | 33.1 (1.000 [1.000, 1.000]; forced 1.000) | 69.3 (1.000 [1.000, 1.000]; forced 1.000) | 81.0 (1.000 [1.000, 1.000]; forced 1.000) |
| unquantized, no cluster limit, size-blind | 31.9 (0.963 [0.951, 0.989]; forced 0.982) | 70.7 (1.020 [0.999, 1.036]; forced 1.027) | 81.6 (1.007 [1.005, 1.008]; forced 1.009) |
| unquantized, no cluster limit, new angle table | 33.5 (1.013 [1.006, 1.027]; forced 0.999) | 70.7 (1.021 [1.001, 1.025]; forced 0.997) | 81.5 (1.006 [1.004, 1.008]; forced 1.000) |
| network, float | 32.5 (0.982 [0.967, 1.008]; forced 0.983) | 70.2 (1.012 [0.986, 1.028]; forced 1.031) | 81.7 (1.008 [1.005, 1.010]; forced 1.009) |
| x F / y F / alpha F / beta F, cap of three chosen at random | 32.7 (0.987 [0.974, 1.017]; forced 0.983) | 71.0 (1.024 [0.998, 1.043]; forced 1.031) | 81.7 (1.008 [1.005, 1.011]; forced 1.009) |
| x F / y F / alpha F / beta F, all clusters sent | 32.4 (0.979 [0.964, 1.004]; forced 0.983) | 70.2 (1.013 [0.986, 1.028]; forced 1.031) | 81.6 (1.007 [1.005, 1.010]; forced 1.009) |
| bending-angle only, float (F/F/0/F) | 32.8 (0.989 [0.974, 1.021]; forced 0.983) | 70.1 (1.011 [0.982, 1.022]; forced 1.031) | 81.8 (1.009 [1.006, 1.011]; forced 1.009) |
| x F / y F / alpha 0 / beta F, all clusters sent | 32.8 (0.989 [0.972, 1.021]; forced 0.983) | 70.1 (1.012 [0.983, 1.023]; forced 1.031) | 81.7 (1.008 [1.006, 1.011]; forced 1.009) |
| 4/4/4/4, sub-area | 79.6 (2.405 [2.350, 2.503]; forced 2.368) | 112.9 (1.628 [1.568, 1.709]; forced 1.600) | 128.7 (1.588 [1.580, 1.596]; forced 1.588) |
| 4/4/4/4 (x 150 µm, y 150 µm), cap of three chosen at random | 78.9 (2.383 [2.332, 2.483]; forced 2.368) | 113.6 (1.640 [1.574, 1.712]; forced 1.600) | 128.8 (1.589 [1.580, 1.597]; forced 1.588) |
| 4/4/4/4 (x 150 µm, y 150 µm), all clusters sent | 78.9 (2.383 [2.334, 2.482]; forced 2.368) | 112.7 (1.626 [1.565, 1.703]; forced 1.600) | 128.7 (1.588 [1.579, 1.596]; forced 1.588) |
| bending-angle only 6/6/0/4, sub-area | 44.9 (1.356 [1.319, 1.403]; forced 1.351) | 71.2 (1.027 [0.996, 1.068]; forced 1.050) | 89.4 (1.103 [1.098, 1.107]; forced 1.108) |
| 6/6/0/4 (x 37.5 µm, y 37.5 µm), cap of three chosen at random | 44.8 (1.353 [1.316, 1.398]; forced 1.351) | 72.0 (1.039 [1.007, 1.080]; forced 1.050) | 89.4 (1.103 [1.098, 1.108]; forced 1.108) |
| 6/6/0/4 (x 37.5 µm, y 37.5 µm), all clusters sent | 44.8 (1.353 [1.314, 1.398]; forced 1.351) | 71.2 (1.027 [0.995, 1.068]; forced 1.050) | 89.3 (1.102 [1.097, 1.107]; forced 1.108) |

- network, float, all clusters sent ÷ capped, b/c daughters, pT >= 5 GeV: 0.997 [0.994, 1.001] (-0.6 sd)
- network, float, all clusters sent ÷ capped, b/c daughters, pT 2-5 GeV: 1.001 [1.000, 1.004] (+0.1 sd)
- network, float, all clusters sent ÷ capped, prompt, all: 1.000 [0.999, 1.000] (-1.8 sd)
- network, float, cap at random ÷ this scan's cap, b/c daughters, pT >= 5 GeV: 1.006 [1.002, 1.016] (+0.7 sd)
- network, float, cap at random ÷ this scan's cap, b/c daughters, pT 2-5 GeV: 1.012 [1.005, 1.024] (+1.2 sd)
- network, float, cap at random ÷ this scan's cap, prompt, all: 1.000 [1.000, 1.001] (+1.4 sd)
- bending-angle only, float (F/F/0/F), all clusters sent ÷ capped, b/c daughters, pT >= 5 GeV: 1.000 [0.994, 1.001] (-0.0 sd)
- bending-angle only, float (F/F/0/F), all clusters sent ÷ capped, b/c daughters, pT 2-5 GeV: 1.001 [1.000, 1.004] (+0.3 sd)
- bending-angle only, float (F/F/0/F), all clusters sent ÷ capped, prompt, all: 1.000 [0.999, 1.000] (-1.1 sd)
- 4/4/4/4, sub-area, all clusters sent ÷ capped, b/c daughters, pT >= 5 GeV: 0.991 [0.987, 0.997] (-1.7 sd)
- 4/4/4/4, sub-area, all clusters sent ÷ capped, b/c daughters, pT 2-5 GeV: 0.998 [0.996, 1.000] (-0.5 sd)
- 4/4/4/4, sub-area, all clusters sent ÷ capped, prompt, all: 1.000 [0.999, 1.000] (-0.9 sd)
- 4/4/4/4, sub-area, cap at random ÷ this scan's cap, b/c daughters, pT >= 5 GeV: 0.991 [0.986, 0.998] (-1.5 sd)
- 4/4/4/4, sub-area, cap at random ÷ this scan's cap, b/c daughters, pT 2-5 GeV: 1.007 [1.000, 1.007] (+1.4 sd)
- 4/4/4/4, sub-area, cap at random ÷ this scan's cap, prompt, all: 1.000 [1.000, 1.001] (+1.2 sd)
- bending-angle only 6/6/0/4, sub-area, all clusters sent ÷ capped, b/c daughters, pT >= 5 GeV: 0.998 [0.992, 1.000] (-0.5 sd)
- bending-angle only 6/6/0/4, sub-area, all clusters sent ÷ capped, b/c daughters, pT 2-5 GeV: 1.000 [0.999, 1.003] (+0.0 sd)
- bending-angle only 6/6/0/4, sub-area, all clusters sent ÷ capped, prompt, all: 0.999 [0.999, 1.000] (-2.1 sd)
- bending-angle only 6/6/0/4, sub-area, cap at random ÷ this scan's cap, b/c daughters, pT >= 5 GeV: 0.998 [0.992, 1.000] (-0.4 sd)
- bending-angle only 6/6/0/4, sub-area, cap at random ÷ this scan's cap, b/c daughters, pT 2-5 GeV: 1.012 [1.003, 1.021] (+1.3 sd)
- bending-angle only 6/6/0/4, sub-area, cap at random ÷ this scan's cap, prompt, all: 1.001 [1.000, 1.001] (+1.7 sd)

#### IAAA: b/c daughters and displaced tracks, d0 68 % half-width [µm] (ratio to "unquantized, no cluster limit" ± sd); |η| inclusive; per cell, not simultaneous

| quantization scenario | b/c daughters, pT 2-5 GeV (n = 1,380) | b/c daughters, pT >= 5 GeV (n = 2,153) | displaced inside IL1, pT 2-5 GeV (n = 2,586) | displaced inside IL1, pT >= 5 GeV (n = 317) | b/c daughters, all pT (n = 3,533) | displaced inside IL1, all pT (n = 2,903) | born beyond IL1, all pT (n = 4,577) |
|---|---|---|---|---|---|---|---|
| unquantized, no cluster limit | 69.3 (1.000 ± 0.000) | 33.1 (1.000 ± 0.000) | 89.1 (1.000 ± 0.000) | 34.9 (1.000 ± 0.000) | 45.9 (1.000 ± 0.000) | 83.7 (1.000 ± 0.000) | 1294.1 (1.000 ± 0.000) |
| unquantized, no cluster limit, size-blind | 70.7 (1.020 ± 0.019) | 31.9 (0.963 ± 0.019) | 89.5 (1.005 ± 0.009) | 34.1 (0.976 ± 0.039) | 46.2 (1.008 ± 0.015) | 84.3 (1.006 ± 0.009) | 1295.2 (1.001 ± 0.005) |
| unquantized, no cluster limit, new angle table | 70.7 (1.021 ± 0.012) | 33.5 (1.013 ± 0.010) | 88.1 (0.990 ± 0.009) | 35.2 (1.007 ± 0.023) | 46.5 (1.015 ± 0.009) | 83.4 (0.997 ± 0.008) | 1278.7 (0.988 ± 0.017) |
| network, float | 70.2 (1.012 ± 0.022) | 32.5 (0.982 ± 0.021) | 89.1 (1.000 ± 0.013) | 34.6 (0.992 ± 0.043) | 46.9 (1.022 ± 0.018) | 83.8 (1.000 ± 0.013) | 1273.0 (0.984 ± 0.023) |
| 4/4/4/4, sub-area | 112.9 (1.628 ± 0.070) | 79.6 (2.405 ± 0.076) | 134.5 (1.510 ± 0.044) | 86.8 (2.486 ± 0.164) | 92.3 (2.013 ± 0.055) | 129.1 (1.542 ± 0.042) | 1234.4 (0.954 ± 0.025) |
| 4/4/4/4, whole sensor | 234.7 (3.386 ± 0.158) | 176.8 (5.340 ± 0.194) | 274.8 (3.085 ± 0.092) | 201.4 (5.768 ± 0.454) | 201.2 (4.388 ± 0.137) | 264.1 (3.155 ± 0.096) | 1252.6 (0.968 ± 0.030) |
| bending-angle only 6/6/0/4, sub-area | 71.2 (1.027 ± 0.037) | 44.9 (1.356 ± 0.042) | 95.5 (1.073 ± 0.022) | 46.4 (1.328 ± 0.117) | 54.5 (1.188 ± 0.034) | 90.1 (1.076 ± 0.021) | 1231.9 (0.952 ± 0.025) |
| bending-angle only 6/6/0/4, whole sensor | 112.3 (1.620 ± 0.070) | 78.9 (2.383 ± 0.074) | 134.3 (1.508 ± 0.043) | 86.8 (2.486 ± 0.162) | 92.3 (2.012 ± 0.056) | 128.6 (1.536 ± 0.041) | 1190.0 (0.920 ± 0.026) |
| bending-angle only, float (F/F/0/F) | 70.1 (1.011 ± 0.021) | 32.8 (0.989 ± 0.024) | 89.0 (1.000 ± 0.013) | 35.0 (1.002 ± 0.049) | 46.6 (1.016 ± 0.019) | 84.4 (1.008 ± 0.013) | 1222.6 (0.945 ± 0.025) |
| positions only, float (F/F/0/0) | 69.7 (1.006 ± 0.021) | 32.3 (0.975 ± 0.022) | 88.5 (0.994 ± 0.012) | 34.6 (0.990 ± 0.045) | 46.2 (1.007 ± 0.017) | 83.8 (1.001 ± 0.013) | 1254.6 (0.969 ± 0.021) |
| 5/5/3/3 (x 75 µm, y 75 µm) | 83.9 (1.210 ± 0.052) | 55.8 (1.684 ± 0.054) | 107.7 (1.209 ± 0.031) | 61.4 (1.759 ± 0.142) | 66.4 (1.448 ± 0.039) | 103.0 (1.230 ± 0.030) | 1242.3 (0.960 ± 0.024) |
| 6/6/2/2 (x 37.5 µm, y 37.5 µm) | 72.1 (1.040 ± 0.038) | 44.9 (1.357 ± 0.043) | 96.4 (1.082 ± 0.022) | 47.8 (1.369 ± 0.118) | 55.1 (1.202 ± 0.034) | 90.6 (1.082 ± 0.022) | 1282.8 (0.991 ± 0.022) |
| 5/6/2/3 (x 75 µm, y 37.5 µm) | 71.5 (1.031 ± 0.040) | 44.3 (1.337 ± 0.044) | 96.0 (1.078 ± 0.025) | 47.5 (1.359 ± 0.112) | 54.3 (1.185 ± 0.033) | 89.9 (1.074 ± 0.021) | 1219.8 (0.943 ± 0.024) |
| 4/6/3/3 (x 150 µm, y 37.5 µm) | 73.1 (1.054 ± 0.039) | 44.7 (1.350 ± 0.043) | 97.5 (1.095 ± 0.022) | 47.0 (1.345 ± 0.106) | 54.7 (1.192 ± 0.032) | 91.4 (1.092 ± 0.022) | 1277.7 (0.987 ± 0.025) |
| 4/7/2/3 (x 150 µm, y 18.75 µm) | 70.0 (1.010 ± 0.029) | 38.8 (1.172 ± 0.034) | 92.3 (1.037 ± 0.021) | 38.7 (1.109 ± 0.076) | 49.8 (1.086 ± 0.024) | 87.2 (1.041 ± 0.018) | 1231.9 (0.952 ± 0.023) |
| 5/7/2/2 (x 75 µm, y 18.75 µm) | 69.8 (1.008 ± 0.030) | 38.0 (1.148 ± 0.035) | 91.3 (1.026 ± 0.021) | 40.0 (1.144 ± 0.078) | 50.1 (1.093 ± 0.024) | 86.9 (1.037 ± 0.017) | 1273.9 (0.984 ± 0.021) |
| 6/7/0/3 (x 37.5 µm, y 18.75 µm) | 69.5 (1.003 ± 0.029) | 39.0 (1.177 ± 0.036) | 90.9 (1.021 ± 0.021) | 39.0 (1.116 ± 0.085) | 50.1 (1.092 ± 0.023) | 86.6 (1.035 ± 0.018) | 1211.1 (0.936 ± 0.024) |
| bending-angle only 6/6/0/4, sub-area | 71.2 (1.027 ± 0.037) | 44.9 (1.356 ± 0.042) | 95.5 (1.073 ± 0.022) | 46.4 (1.328 ± 0.117) | 54.5 (1.188 ± 0.034) | 90.1 (1.076 ± 0.021) | 1231.9 (0.952 ± 0.025) |
| 7/7/0/2 (x 18.75 µm, y 18.75 µm) | 69.8 (1.007 ± 0.031) | 38.4 (1.161 ± 0.032) | 90.9 (1.020 ± 0.022) | 39.0 (1.117 ± 0.082) | 50.1 (1.092 ± 0.023) | 86.9 (1.037 ± 0.016) | 1260.9 (0.974 ± 0.023) |
| 8/8/0/0 (x 9.375 µm, y 9.375 µm) | 71.9 (1.037 ± 0.026) | 34.0 (1.026 ± 0.027) | 89.4 (1.004 ± 0.014) | 34.6 (0.991 ± 0.060) | 47.8 (1.042 ± 0.020) | 84.0 (1.003 ± 0.017) | 1252.8 (0.968 ± 0.021) |
| x F / y F / alpha F / beta F, all clusters sent | 70.2 (1.013 ± 0.022) | 32.4 (0.979 ± 0.021) | 89.1 (1.000 ± 0.013) | 34.3 (0.981 ± 0.042) | 46.7 (1.019 ± 0.017) | 83.8 (1.000 ± 0.013) | 1273.0 (0.984 ± 0.023) |
| 4/4/4/4 (x 150 µm, y 150 µm), all clusters sent | 112.7 (1.626 ± 0.069) | 78.9 (2.383 ± 0.075) | 134.5 (1.510 ± 0.043) | 86.4 (2.473 ± 0.165) | 91.7 (1.999 ± 0.055) | 129.1 (1.542 ± 0.042) | 1236.6 (0.956 ± 0.025) |

#### IAAA: b/c daughters and displaced tracks, z0 68 % half-width [µm] (ratio to "unquantized, no cluster limit" ± sd); |η| inclusive; per cell, not simultaneous

| quantization scenario | b/c daughters, pT 2-5 GeV (n = 1,380) | b/c daughters, pT >= 5 GeV (n = 2,153) | displaced inside IL1, pT 2-5 GeV (n = 2,586) | displaced inside IL1, pT >= 5 GeV (n = 317) | b/c daughters, all pT (n = 3,533) | displaced inside IL1, all pT (n = 2,903) | born beyond IL1, all pT (n = 4,577) |
|---|---|---|---|---|---|---|---|
| unquantized, no cluster limit | 121.8 (1.000 ± 0.000) | 69.9 (1.000 ± 0.000) | 192.3 (1.000 ± 0.000) | 64.3 (1.000 ± 0.000) | 89.0 (1.000 ± 0.000) | 176.1 (1.000 ± 0.000) | 3509.0 (1.000 ± 0.000) |
| unquantized, no cluster limit, size-blind | 120.3 (0.988 ± 0.016) | 69.5 (0.994 ± 0.013) | 192.6 (1.002 ± 0.010) | 65.6 (1.021 ± 0.034) | 89.6 (1.008 ± 0.010) | 179.7 (1.020 ± 0.011) | 3507.7 (1.000 ± 0.004) |
| unquantized, no cluster limit, new angle table | 124.4 (1.022 ± 0.014) | 70.3 (1.005 ± 0.008) | 192.4 (1.001 ± 0.015) | 64.1 (0.998 ± 0.026) | 89.5 (1.006 ± 0.008) | 177.7 (1.009 ± 0.015) | 3531.2 (1.006 ± 0.016) |
| network, float | 119.3 (0.980 ± 0.023) | 70.5 (1.008 ± 0.016) | 194.9 (1.014 ± 0.020) | 64.3 (1.000 ± 0.037) | 89.4 (1.004 ± 0.013) | 180.0 (1.022 ± 0.020) | 3435.1 (0.979 ± 0.022) |
| 4/4/4/4, sub-area | 173.6 (1.426 ± 0.063) | 123.1 (1.760 ± 0.061) | 234.8 (1.221 ± 0.045) | 124.5 (1.937 ± 0.164) | 138.3 (1.555 ± 0.045) | 221.8 (1.260 ± 0.044) | 3391.4 (0.966 ± 0.022) |
| 4/4/4/4, whole sensor | 318.6 (2.617 ± 0.130) | 278.5 (3.981 ± 0.130) | 417.5 (2.172 ± 0.089) | 264.3 (4.112 ± 0.370) | 292.8 (3.290 ± 0.107) | 398.6 (2.264 ± 0.085) | 3534.3 (1.007 ± 0.030) |
| bending-angle only 6/6/0/4, sub-area | 128.7 (1.057 ± 0.032) | 77.4 (1.106 ± 0.029) | 197.5 (1.027 ± 0.026) | 68.8 (1.070 ± 0.069) | 95.6 (1.074 ± 0.023) | 179.9 (1.022 ± 0.026) | 3279.4 (0.935 ± 0.024) |
| bending-angle only 6/6/0/4, whole sensor | 174.7 (1.435 ± 0.062) | 124.7 (1.783 ± 0.062) | 234.3 (1.219 ± 0.045) | 123.6 (1.923 ± 0.162) | 140.6 (1.581 ± 0.046) | 220.7 (1.254 ± 0.045) | 3235.5 (0.922 ± 0.023) |
| bending-angle only, float (F/F/0/F) | 119.1 (0.978 ± 0.021) | 70.8 (1.013 ± 0.016) | 195.1 (1.015 ± 0.020) | 63.6 (0.989 ± 0.038) | 89.6 (1.007 ± 0.013) | 180.9 (1.027 ± 0.020) | 3332.0 (0.950 ± 0.024) |
| positions only, float (F/F/0/0) | 121.3 (0.996 ± 0.021) | 71.0 (1.015 ± 0.018) | 191.4 (0.995 ± 0.018) | 65.6 (1.021 ± 0.042) | 90.7 (1.019 ± 0.014) | 178.5 (1.014 ± 0.018) | 3345.8 (0.953 ± 0.022) |
| 5/5/3/3 (x 75 µm, y 75 µm) | 144.6 (1.187 ± 0.045) | 91.5 (1.309 ± 0.041) | 221.9 (1.154 ± 0.038) | 86.8 (1.350 ± 0.104) | 110.6 (1.243 ± 0.032) | 198.2 (1.125 ± 0.037) | 3466.2 (0.988 ± 0.023) |
| 6/6/2/2 (x 37.5 µm, y 37.5 µm) | 129.9 (1.067 ± 0.033) | 76.7 (1.096 ± 0.031) | 197.4 (1.027 ± 0.026) | 69.1 (1.075 ± 0.071) | 95.7 (1.075 ± 0.023) | 179.9 (1.022 ± 0.027) | 3354.8 (0.956 ± 0.024) |
| 5/6/2/3 (x 75 µm, y 37.5 µm) | 140.2 (1.152 ± 0.038) | 92.1 (1.317 ± 0.043) | 215.6 (1.122 ± 0.038) | 86.9 (1.353 ± 0.103) | 110.5 (1.242 ± 0.031) | 195.5 (1.110 ± 0.035) | 3370.7 (0.961 ± 0.024) |
| 4/6/3/3 (x 150 µm, y 37.5 µm) | 175.4 (1.441 ± 0.062) | 122.3 (1.749 ± 0.059) | 234.1 (1.217 ± 0.045) | 121.8 (1.895 ± 0.151) | 139.1 (1.563 ± 0.045) | 217.9 (1.238 ± 0.043) | 3387.7 (0.965 ± 0.023) |
| 4/7/2/3 (x 150 µm, y 18.75 µm) | 177.0 (1.454 ± 0.065) | 122.9 (1.758 ± 0.061) | 236.3 (1.229 ± 0.044) | 122.2 (1.901 ± 0.168) | 139.9 (1.572 ± 0.046) | 218.2 (1.239 ± 0.041) | 3301.0 (0.941 ± 0.023) |
| 5/7/2/2 (x 75 µm, y 18.75 µm) | 140.2 (1.151 ± 0.039) | 92.8 (1.327 ± 0.042) | 213.3 (1.109 ± 0.034) | 87.0 (1.353 ± 0.105) | 111.1 (1.249 ± 0.032) | 197.7 (1.123 ± 0.031) | 3347.1 (0.954 ± 0.024) |
| 6/7/0/3 (x 37.5 µm, y 18.75 µm) | 129.2 (1.061 ± 0.034) | 77.8 (1.112 ± 0.028) | 197.3 (1.026 ± 0.025) | 69.2 (1.076 ± 0.078) | 97.0 (1.090 ± 0.022) | 182.8 (1.038 ± 0.025) | 3321.2 (0.946 ± 0.026) |
| bending-angle only 6/6/0/4, sub-area | 128.7 (1.057 ± 0.032) | 77.4 (1.106 ± 0.029) | 197.5 (1.027 ± 0.026) | 68.8 (1.070 ± 0.069) | 95.6 (1.074 ± 0.023) | 179.9 (1.022 ± 0.026) | 3279.4 (0.935 ± 0.024) |
| 7/7/0/2 (x 18.75 µm, y 18.75 µm) | 128.1 (1.052 ± 0.028) | 73.1 (1.046 ± 0.023) | 193.4 (1.006 ± 0.022) | 68.0 (1.059 ± 0.061) | 93.6 (1.052 ± 0.019) | 179.1 (1.017 ± 0.025) | 3363.4 (0.958 ± 0.023) |
| 8/8/0/0 (x 9.375 µm, y 9.375 µm) | 124.0 (1.018 ± 0.023) | 71.5 (1.022 ± 0.020) | 190.7 (0.992 ± 0.020) | 70.4 (1.095 ± 0.057) | 90.4 (1.016 ± 0.015) | 175.2 (0.995 ± 0.018) | 3329.3 (0.949 ± 0.022) |
| x F / y F / alpha F / beta F, all clusters sent | 119.1 (0.978 ± 0.022) | 69.6 (0.995 ± 0.015) | 194.9 (1.014 ± 0.020) | 64.3 (1.000 ± 0.038) | 88.7 (0.997 ± 0.012) | 180.0 (1.022 ± 0.020) | 3420.5 (0.975 ± 0.022) |
| 4/4/4/4 (x 150 µm, y 150 µm), all clusters sent | 173.1 (1.422 ± 0.063) | 122.1 (1.745 ± 0.060) | 234.7 (1.221 ± 0.045) | 124.5 (1.937 ± 0.161) | 137.4 (1.545 ± 0.046) | 221.7 (1.259 ± 0.044) | 3381.3 (0.964 ± 0.022) |

#### IAAA: secondary: separation of b/c-daughter tracks from prompt tracks (area under the curve), and prompt tails

Differences are to "unquantized, no cluster limit" with the paired bootstrap sd. The |d0| separation saturates on long-lived daughters, so it is also given for daughters with true |d0| < 200 µm.

| quantization scenario | by \|d0\| | by \|d0\|/σ(d0) | by \|d0\|, true \|d0\| < 200 µm | by \|d0\|/σ(d0), true \|d0\| < 200 µm | prompt share with \|d0 − true\| > 100 µm |
|---|---|---|---|---|---|
| unquantized, no cluster limit | 0.7069 (+0.0000 ± 0.0000) | 0.7953 (+0.0000 ± 0.0000) | 0.5685 (+0.0000 ± 0.0000) | 0.6936 (+0.0000 ± 0.0000) | 0.2514 ± 0.0017 |
| unquantized, no cluster limit, size-blind | 0.7052 (-0.0017 ± 0.0011) | 0.7923 (-0.0031 ± 0.0019) | 0.5666 (-0.0018 ± 0.0017) | 0.6888 (-0.0048 ± 0.0029) | 0.2542 ± 0.0017 |
| unquantized, no cluster limit, new angle table | 0.7058 (-0.0011 ± 0.0007) | 0.7937 (-0.0017 ± 0.0008) | 0.5673 (-0.0011 ± 0.0010) | 0.6913 (-0.0022 ± 0.0011) | 0.2539 ± 0.0017 |
| network, float | 0.7059 (-0.0010 ± 0.0016) | 0.7911 (-0.0043 ± 0.0022) | 0.5684 (-0.0001 ± 0.0024) | 0.6877 (-0.0059 ± 0.0034) | 0.2551 ± 0.0017 |
| 4/4/4/4, sub-area | 0.6609 (-0.0460 ± 0.0043) | 0.7215 (-0.0738 ± 0.0050) | 0.5120 (-0.0565 ± 0.0064) | 0.5949 (-0.0986 ± 0.0074) | 0.4259 ± 0.0020 |
| 4/4/4/4, whole sensor | 0.5791 (-0.1278 ± 0.0055) | 0.6407 (-0.1547 ± 0.0061) | 0.4457 (-0.1227 ± 0.0076) | 0.5185 (-0.1750 ± 0.0088) | 0.6861 ± 0.0018 |
| bending-angle only 6/6/0/4, sub-area | 0.7027 (-0.0042 ± 0.0029) | 0.7733 (-0.0221 ± 0.0038) | 0.5663 (-0.0022 ± 0.0045) | 0.6642 (-0.0294 ± 0.0057) | 0.2804 ± 0.0017 |
| bending-angle only 6/6/0/4, whole sensor | 0.6600 (-0.0469 ± 0.0042) | 0.7206 (-0.0747 ± 0.0050) | 0.5119 (-0.0566 ± 0.0064) | 0.5947 (-0.0989 ± 0.0074) | 0.4278 ± 0.0020 |
| bending-angle only, float (F/F/0/F) | 0.7047 (-0.0022 ± 0.0015) | 0.7908 (-0.0045 ± 0.0022) | 0.5676 (-0.0008 ± 0.0023) | 0.6878 (-0.0058 ± 0.0033) | 0.2559 ± 0.0017 |
| positions only, float (F/F/0/0) | 0.7019 (-0.0050 ± 0.0015) | 0.7882 (-0.0071 ± 0.0022) | 0.5645 (-0.0040 ± 0.0022) | 0.6845 (-0.0090 ± 0.0033) | 0.2579 ± 0.0018 |
| 5/5/3/3 (x 75 µm, y 75 µm) | 0.6853 (-0.0216 ± 0.0033) | 0.7483 (-0.0471 ± 0.0040) | 0.5393 (-0.0291 ± 0.0051) | 0.6269 (-0.0666 ± 0.0061) | 0.3302 ± 0.0019 |
| 6/6/2/2 (x 37.5 µm, y 37.5 µm) | 0.7008 (-0.0061 ± 0.0028) | 0.7717 (-0.0236 ± 0.0037) | 0.5636 (-0.0048 ± 0.0043) | 0.6625 (-0.0310 ± 0.0056) | 0.2816 ± 0.0018 |
| 5/6/2/3 (x 75 µm, y 37.5 µm) | 0.7009 (-0.0060 ± 0.0029) | 0.7719 (-0.0234 ± 0.0038) | 0.5630 (-0.0054 ± 0.0045) | 0.6622 (-0.0313 ± 0.0057) | 0.2810 ± 0.0017 |
| 4/6/3/3 (x 150 µm, y 37.5 µm) | 0.7043 (-0.0026 ± 0.0028) | 0.7752 (-0.0202 ± 0.0036) | 0.5673 (-0.0011 ± 0.0044) | 0.6662 (-0.0273 ± 0.0056) | 0.2799 ± 0.0018 |
| 4/7/2/3 (x 150 µm, y 18.75 µm) | 0.7061 (-0.0008 ± 0.0022) | 0.7843 (-0.0110 ± 0.0031) | 0.5699 (+0.0015 ± 0.0033) | 0.6794 (-0.0141 ± 0.0047) | 0.2618 ± 0.0017 |
| 5/7/2/2 (x 75 µm, y 18.75 µm) | 0.7037 (-0.0032 ± 0.0021) | 0.7820 (-0.0134 ± 0.0030) | 0.5668 (-0.0016 ± 0.0033) | 0.6764 (-0.0171 ± 0.0046) | 0.2630 ± 0.0017 |
| 6/7/0/3 (x 37.5 µm, y 18.75 µm) | 0.7044 (-0.0026 ± 0.0022) | 0.7828 (-0.0126 ± 0.0030) | 0.5677 (-0.0007 ± 0.0034) | 0.6770 (-0.0166 ± 0.0046) | 0.2625 ± 0.0017 |
| bending-angle only 6/6/0/4, sub-area | 0.7027 (-0.0042 ± 0.0029) | 0.7733 (-0.0221 ± 0.0038) | 0.5663 (-0.0022 ± 0.0045) | 0.6642 (-0.0294 ± 0.0057) | 0.2804 ± 0.0017 |
| 7/7/0/2 (x 18.75 µm, y 18.75 µm) | 0.7043 (-0.0026 ± 0.0022) | 0.7826 (-0.0128 ± 0.0030) | 0.5683 (-0.0002 ± 0.0033) | 0.6769 (-0.0167 ± 0.0046) | 0.2641 ± 0.0017 |
| 8/8/0/0 (x 9.375 µm, y 9.375 µm) | 0.7025 (-0.0044 ± 0.0017) | 0.7859 (-0.0094 ± 0.0025) | 0.5659 (-0.0026 ± 0.0026) | 0.6817 (-0.0118 ± 0.0038) | 0.2606 ± 0.0018 |
| x F / y F / alpha F / beta F, all clusters sent | 0.7058 (-0.0011 ± 0.0015) | 0.7923 (-0.0030 ± 0.0021) | 0.5681 (-0.0004 ± 0.0024) | 0.6893 (-0.0042 ± 0.0032) | 0.2549 ± 0.0017 |
| 4/4/4/4 (x 150 µm, y 150 µm), all clusters sent | 0.6601 (-0.0468 ± 0.0043) | 0.7211 (-0.0743 ± 0.0050) | 0.5105 (-0.0580 ± 0.0065) | 0.5938 (-0.0997 ± 0.0075) | 0.4257 ± 0.0020 |

## 6a. The cap of three: ranked by pT against chosen at random, and what the ranking still loses

#### What the pT-ranked cap still drops on barrel layer 1

Crossing clusters of prompt tracks (true pT ≥ 2 GeV) on barrel layer 1. Ranking quantity = the cluster's pT from the network's unquantized bending angle β, assuming d0 = 0 (a cluster with no usable value ranks last). The angles are placeholders, so this is a reading of the emulation, not of the sensor.

Scale to keep in mind (an estimate, not measured here): at the radius of barrel layer 1, about 3 cm, a 2 GeV track is bent by about 0.3 × 3.8 T × 0.03 m / (2 × 2 GeV) ≈ 9 mrad against the beam-line direction, and less at higher pT, while the emulated bending-angle residual is tens of mrad wide. A pT computed from one cluster's angle is then set mostly by the residual and comes out far below the true pT; the tables below show how far.

**AAAA** (70,443 crossing clusters): 7.2 % sit in a sub-area holding more than three clusters. Dropped by the pT-ranked cap: 1.48 % of all (20.5 % of those in such sub-areas); by the cap at random: 2.13 % (29.5 %). Ranking quantity ÷ true pT over all crossing clusters: 16 / 50 / 84 % quantiles 0.05 / 0.14 / 0.48; below half the true pT for 84.7 %; no value for 0.0 %. Dropped share by true pT: 2-3 GeV: 1.26 %, 3-5 GeV: 1.46 %, 5-10 GeV: 2.70 %, > 10 GeV: 5.37 %.

| group | n | pT from bending, 16 / 50 / 84 % [GeV] | below 2 GeV or no value | below 1 GeV or no value | true pT, 16 / 50 / 84 % [GeV] | median pT from bending ÷ true pT |
|---|---|---|---|---|---|---|
| kept, sub-area with more than three clusters | 4,033 | 0.21 / 0.44 / 1.44 | 88.6 % | 76.6 % | 2.15 / 2.63 / 4.61 | 0.15 |
| dropped | 1,042 | 0.08 / 0.14 / 0.26 | 100.0 % | 99.9 % | 2.16 / 2.78 / 5.56 | 0.04 |
| all crossing clusters | 70,443 | 0.16 / 0.38 / 1.31 | 89.5 % | 79.3 % | 2.14 / 2.56 / 3.79 | 0.14 |

![cap look](results/ptcap/fig/cap_look_AAAA.png)

**AAAI** (70,443 crossing clusters): 7.2 % sit in a sub-area holding more than three clusters. Dropped by the pT-ranked cap: 1.48 % of all (20.5 % of those in such sub-areas); by the cap at random: 2.13 % (29.5 %). Ranking quantity ÷ true pT over all crossing clusters: 16 / 50 / 84 % quantiles 0.05 / 0.14 / 0.48; below half the true pT for 84.7 %; no value for 0.0 %. Dropped share by true pT: 2-3 GeV: 1.26 %, 3-5 GeV: 1.46 %, 5-10 GeV: 2.70 %, > 10 GeV: 5.37 %.

| group | n | pT from bending, 16 / 50 / 84 % [GeV] | below 2 GeV or no value | below 1 GeV or no value | true pT, 16 / 50 / 84 % [GeV] | median pT from bending ÷ true pT |
|---|---|---|---|---|---|---|
| kept, sub-area with more than three clusters | 4,033 | 0.21 / 0.44 / 1.44 | 88.6 % | 76.6 % | 2.15 / 2.63 / 4.61 | 0.15 |
| dropped | 1,042 | 0.08 / 0.14 / 0.26 | 100.0 % | 99.9 % | 2.16 / 2.78 / 5.56 | 0.04 |
| all crossing clusters | 70,443 | 0.16 / 0.38 / 1.31 | 89.5 % | 79.3 % | 2.14 / 2.56 / 3.79 | 0.14 |

![cap look](results/ptcap/fig/cap_look_AAAI.png)

IAAA: no barrel layer 1 in this detector scenario.


#### ptcap against first scan: summary (ratio ptcap ÷ first scan, paired by event, 68 % band)

- AAAA, d0, prompt, all: 106 quantization scenarios under the cap, ratios 0.994 to 0.999 (median 0.996); network, float 0.996 [0.994, 0.996]; 4/4/4/4, sub-area 0.995 [0.994, 0.996]; bending-angle only 6/6/0/4, sub-area 0.996 [0.995, 0.997]; 8/8/0/0 (x 9.375 µm, y 9.375 µm) 0.995 [0.993, 0.995].
- AAAA, d0, b/c daughters, pT 2-5 GeV: 106 quantization scenarios under the cap, ratios 0.983 to 1.021 (median 1.001); network, float 1.000 [0.988, 1.014]; 4/4/4/4, sub-area 0.995 [0.983, 1.001]; bending-angle only 6/6/0/4, sub-area 1.002 [0.996, 1.017]; 8/8/0/0 (x 9.375 µm, y 9.375 µm) 1.000 [0.983, 1.016].
- AAAA, d0, b/c daughters, pT >= 5 GeV: 106 quantization scenarios under the cap, ratios 0.973 to 1.013 (median 0.994); network, float 0.989 [0.973, 1.004]; 4/4/4/4, sub-area 0.996 [0.985, 1.006]; bending-angle only 6/6/0/4, sub-area 0.990 [0.972, 0.994]; 8/8/0/0 (x 9.375 µm, y 9.375 µm) 0.993 [0.976, 1.001].
- AAAA, z0, prompt, all: 106 quantization scenarios under the cap, ratios 0.993 to 0.997 (median 0.995); network, float 0.994 [0.994, 0.997]; 4/4/4/4, sub-area 0.995 [0.994, 0.996]; bending-angle only 6/6/0/4, sub-area 0.995 [0.994, 0.996]; 8/8/0/0 (x 9.375 µm, y 9.375 µm) 0.995 [0.994, 0.997].
- AAAA, z0, b/c daughters, pT 2-5 GeV: 106 quantization scenarios under the cap, ratios 0.949 to 1.006 (median 0.989); network, float 0.996 [0.980, 1.006]; 4/4/4/4, sub-area 0.992 [0.978, 1.005]; bending-angle only 6/6/0/4, sub-area 0.964 [0.956, 0.993]; 8/8/0/0 (x 9.375 µm, y 9.375 µm) 0.985 [0.968, 1.002].
- AAAA, z0, b/c daughters, pT >= 5 GeV: 106 quantization scenarios under the cap, ratios 0.969 to 1.015 (median 0.996); network, float 0.995 [0.975, 1.000]; 4/4/4/4, sub-area 1.000 [0.989, 1.014]; bending-angle only 6/6/0/4, sub-area 0.980 [0.964, 0.991]; 8/8/0/0 (x 9.375 µm, y 9.375 µm) 0.980 [0.969, 1.000].
- AAAI, d0, prompt, all: 106 quantization scenarios under the cap, ratios 0.994 to 0.998 (median 0.995); network, float 0.996 [0.995, 0.997]; 4/4/4/4, sub-area 0.996 [0.994, 0.996]; bending-angle only 6/6/0/4, sub-area 0.994 [0.993, 0.996]; 8/8/0/0 (x 9.375 µm, y 9.375 µm) 0.996 [0.994, 0.997].
- AAAI, d0, b/c daughters, pT 2-5 GeV: 106 quantization scenarios under the cap, ratios 0.974 to 1.018 (median 1.000); network, float 0.982 [0.980, 1.008]; 4/4/4/4, sub-area 1.000 [0.988, 1.011]; bending-angle only 6/6/0/4, sub-area 1.005 [0.994, 1.017]; 8/8/0/0 (x 9.375 µm, y 9.375 µm) 0.986 [0.973, 1.000].
- AAAI, d0, b/c daughters, pT >= 5 GeV: 106 quantization scenarios under the cap, ratios 0.977 to 1.019 (median 0.998); network, float 1.006 [0.994, 1.024]; 4/4/4/4, sub-area 0.990 [0.981, 1.000]; bending-angle only 6/6/0/4, sub-area 0.998 [0.985, 1.006]; 8/8/0/0 (x 9.375 µm, y 9.375 µm) 0.995 [0.978, 1.007].
- AAAI, z0, prompt, all: 106 quantization scenarios under the cap, ratios 0.991 to 0.997 (median 0.994); network, float 0.994 [0.992, 0.996]; 4/4/4/4, sub-area 0.995 [0.993, 0.996]; bending-angle only 6/6/0/4, sub-area 0.993 [0.992, 0.995]; 8/8/0/0 (x 9.375 µm, y 9.375 µm) 0.994 [0.992, 0.995].
- AAAI, z0, b/c daughters, pT 2-5 GeV: 106 quantization scenarios under the cap, ratios 0.966 to 1.019 (median 0.986); network, float 0.986 [0.975, 1.002]; 4/4/4/4, sub-area 0.981 [0.970, 1.000]; bending-angle only 6/6/0/4, sub-area 0.973 [0.957, 0.998]; 8/8/0/0 (x 9.375 µm, y 9.375 µm) 0.986 [0.973, 1.000].
- AAAI, z0, b/c daughters, pT >= 5 GeV: 106 quantization scenarios under the cap, ratios 0.964 to 1.013 (median 0.998); network, float 1.000 [0.987, 1.013]; 4/4/4/4, sub-area 1.000 [0.990, 1.010]; bending-angle only 6/6/0/4, sub-area 0.995 [0.982, 1.005]; 8/8/0/0 (x 9.375 µm, y 9.375 µm) 0.994 [0.980, 1.004].
- IAAA, d0, prompt, all: 106 quantization scenarios under the cap, ratios 0.999 to 1.000 (median 1.000); network, float 1.000 [0.999, 1.000]; 4/4/4/4, sub-area 1.000 [0.999, 1.000]; bending-angle only 6/6/0/4, sub-area 0.999 [0.999, 1.000]; 8/8/0/0 (x 9.375 µm, y 9.375 µm) 1.000 [0.999, 1.000].
- IAAA, d0, b/c daughters, pT 2-5 GeV: 106 quantization scenarios under the cap, ratios 0.966 to 1.000 (median 0.990); network, float 0.989 [0.977, 0.996]; 4/4/4/4, sub-area 0.993 [0.993, 1.000]; bending-angle only 6/6/0/4, sub-area 0.989 [0.979, 0.997]; 8/8/0/0 (x 9.375 µm, y 9.375 µm) 0.991 [0.973, 0.995].
- IAAA, d0, b/c daughters, pT >= 5 GeV: 106 quantization scenarios under the cap, ratios 0.990 to 1.012 (median 1.002); network, float 0.994 [0.984, 0.998]; 4/4/4/4, sub-area 1.009 [1.002, 1.015]; bending-angle only 6/6/0/4, sub-area 1.002 [1.000, 1.008]; 8/8/0/0 (x 9.375 µm, y 9.375 µm) 0.996 [0.990, 1.000].
- IAAA, z0, prompt, all: 106 quantization scenarios under the cap, ratios 0.999 to 1.000 (median 1.000); network, float 1.000 [0.999, 1.000]; 4/4/4/4, sub-area 0.999 [0.999, 1.000]; bending-angle only 6/6/0/4, sub-area 1.000 [0.999, 1.000]; 8/8/0/0 (x 9.375 µm, y 9.375 µm) 1.000 [0.999, 1.000].
- IAAA, z0, b/c daughters, pT 2-5 GeV: 106 quantization scenarios under the cap, ratios 0.987 to 1.012 (median 1.000); network, float 1.000 [1.000, 1.006]; 4/4/4/4, sub-area 0.997 [0.985, 1.000]; bending-angle only 6/6/0/4, sub-area 1.002 [0.999, 1.009]; 8/8/0/0 (x 9.375 µm, y 9.375 µm) 0.997 [0.989, 1.000].
- IAAA, z0, b/c daughters, pT >= 5 GeV: 106 quantization scenarios under the cap, ratios 0.981 to 1.001 (median 0.995); network, float 0.990 [0.986, 0.998]; 4/4/4/4, sub-area 0.996 [0.991, 1.000]; bending-angle only 6/6/0/4, sub-area 0.996 [0.988, 1.000]; 8/8/0/0 (x 9.375 µm, y 9.375 µm) 0.990 [0.987, 1.000].


Full table, every quantization scenario present in both scans: `results/compare_ptcap_vs_first_scan.md`.

## 7. Near full resolution


Single-hit resolution of today's positions on barrel layer 1 (prompt, p ≥ 40 GeV, 568 clusters, AAAA): core RMS 4.1 µm in y, 16.7 µm in x (68 % half-widths 3.7 / 14.9 µm). Network: sensor term 2.0 µm (y) / 7.6 µm (x) in place of today's 3.1 / 12.3 µm.

Measured = "network, float" on today's positions (an upper bound). Model: form A = straight line of width² against single-hit variance through the fine-step points, read at the network's variance; form B = measured width × the forced refit's covariance ratio with position errors scaled to the network. The direct point above 50 GeV was not run.

#### AAAA: d0 against the y resolution

Points of the straight line: network_float, down_y_7b, down_y_8b, down_y_9b, down_y_10b. Below the 98 % same-clusters rule: down_y_7b (same clusters as network, float: 0.941); down_y_8b (same clusters as network, float: 0.965).

| cell | measured upper bound [µm] | form A, straight line [µm] | form B, covariance forecast [µm] | reading by the plan's rule | bits needed at the network's base, model (form A / form B denominators; sub-area bits) |
|---|---|---|---|---|---|
| prompt, all | 35.5 ± 0.2 | 35.1 ± 0.2 | 34.6 ± 0.2 | interval only: 34.6 um (covariance forecast) to 35.5 um (measured stand-in); straight line, informational only: 35.1 um; fewer than 3 fine-step points with >= 98 % of tracks on unchanged clusters (2 of 4 scanned) | 7 (median 7) / 7 (median 7) |
| prompt, |eta| 0-1.1, pT 2-5 GeV | 27.3 ± 0.2 | 26.8 ± 0.2 | 26.5 ± 0.2 | interval only: 26.5 um (covariance forecast) to 27.3 um (measured stand-in); straight line, informational only: 26.8 um; fewer than 3 fine-step points with >= 98 % of tracks on unchanged clusters (2 of 4 scanned) | 8 (median 7) / 8 (median 8) |
| prompt, |eta| 0-1.1, pT >= 5 GeV | 13.6 ± 0.3 | 12.8 ± 0.3 | 11.9 ± 0.3 | interval only: 11.9 um (covariance forecast) to 13.6 um (measured stand-in); straight line, informational only: 12.8 um; fewer than 3 fine-step points with >= 98 % of tracks on unchanged clusters (2 of 4 scanned) | 9 (median 8) / 10 (median 10) |
| prompt, |eta| 1.1-1.8, pT 2-5 GeV | 41.3 ± 0.4 | 40.8 ± 0.4 | 40.5 ± 0.4 | interval only: 40.5 um (covariance forecast) to 41.3 um (measured stand-in); straight line, informational only: 40.8 um; fewer than 3 fine-step points with >= 98 % of tracks on unchanged clusters (2 of 4 scanned) | 7 (median 7) / 7 (median 7) |
| prompt, |eta| 1.1-1.8, pT >= 5 GeV | 18.8 ± 0.6 | 18.1 ± 0.7 | 17.0 ± 0.5 | interval only: 17.0 um (covariance forecast) to 18.8 um (measured stand-in); straight line, informational only: 18.1 um; fewer than 3 fine-step points with >= 98 % of tracks on unchanged clusters (2 of 4 scanned) | 8 (median 8) / 9 (median 9) |
| prompt, |eta| 1.8-2.4, pT 2-5 GeV | 57.6 ± 0.7 | 57.3 ± 0.7 | 56.7 ± 0.7 | interval only: 56.7 um (covariance forecast) to 57.6 um (measured stand-in); straight line, informational only: 57.3 um; fewer than 3 fine-step points with >= 98 % of tracks on unchanged clusters (2 of 4 scanned) | 7 (median 7) / 7 (median 7) |
| prompt, |eta| 1.8-2.4, pT >= 5 GeV | 26.5 ± 1.4 | 26.2 ± 1.3 | 24.6 ± 1.3 | no measurable sensitivity to the y step: network value = measured 26.5 um; fewer than 3 fine-step points with >= 98 % of tracks on unchanged clusters (2 of 4 scanned) | 8 (median 7) / 9 (median 8) |
| prompt, |eta| 1.1-2.4, pT 2-5 GeV | 48.3 ± 0.4 | 48.0 ± 0.4 | 47.6 ± 0.4 | interval only: 47.6 um (covariance forecast) to 48.3 um (measured stand-in); straight line, informational only: 48.0 um; fewer than 3 fine-step points with >= 98 % of tracks on unchanged clusters (2 of 4 scanned); significant curvature (-2.5 sd) | 7 (median 7) / 7 (median 7) |
| prompt, |eta| 1.1-2.4, pT >= 5 GeV | 21.5 ± 0.7 | 20.8 ± 0.7 | 19.6 ± 0.7 | interval only: 19.6 um (covariance forecast) to 21.5 um (measured stand-in); straight line, informational only: 20.8 um; fewer than 3 fine-step points with >= 98 % of tracks on unchanged clusters (2 of 4 scanned) | 8 (median 8) / 9 (median 9) |

#### AAAA: z0 against the x resolution

Points of the straight line: network_float, down_x_5b, down_x_6b, down_x_7b, down_x_8b. Below the 98 % same-clusters rule: down_x_5b (same clusters as network, float: 0.911); down_x_6b (same clusters as network, float: 0.946); down_x_7b (same clusters as network, float: 0.970).

| cell | measured upper bound [µm] | form A, straight line [µm] | form B, covariance forecast [µm] | reading by the plan's rule | bits needed at the network's base, model (form A / form B denominators; sub-area bits) |
|---|---|---|---|---|---|
| prompt, all | 83.6 ± 0.7 | 81.4 ± 0.7 | 77.2 ± 0.7 | interval only: 77.2 um (covariance forecast) to 83.6 um (measured stand-in); straight line, informational only: 81.4 um; fewer than 3 fine-step points with >= 98 % of tracks on unchanged clusters (1 of 4 scanned) | 6 (median 6) / 6 (median 6) |
| prompt, |eta| 0-1.1, pT 2-5 GeV | 44.4 ± 0.3 | 42.1 ± 0.3 | 38.3 ± 0.2 | interval only: 38.3 um (covariance forecast) to 44.4 um (measured stand-in); straight line, informational only: 42.1 um; fewer than 3 fine-step points with >= 98 % of tracks on unchanged clusters (1 of 4 scanned); significant curvature (-2.0 sd) | 6 (median 6) / more than 8 (median more than 8) |
| prompt, |eta| 0-1.1, pT >= 5 GeV | 27.4 ± 0.6 | 24.5 ± 0.7 | 20.7 ± 0.4 | interval only: 20.7 um (covariance forecast) to 27.4 um (measured stand-in); straight line, informational only: 24.5 um; fewer than 3 fine-step points with >= 98 % of tracks on unchanged clusters (1 of 4 scanned) | 7 (median 7) / more than 8 (median more than 8) |
| prompt, |eta| 1.1-1.8, pT 2-5 GeV | 101.4 ± 1.0 | 99.3 ± 1.1 | 97.0 ± 1.0 | interval only: 97.0 um (covariance forecast) to 101.4 um (measured stand-in); straight line, informational only: 99.3 um; fewer than 3 fine-step points with >= 98 % of tracks on unchanged clusters (1 of 4 scanned) | 6 (median 6) / 6 (median 6) |
| prompt, |eta| 1.1-1.8, pT >= 5 GeV | 45.6 ± 1.9 | 41.4 ± 2.0 | 39.1 ± 1.7 | interval only: 39.1 um (covariance forecast) to 45.6 um (measured stand-in); straight line, informational only: 41.4 um; fewer than 3 fine-step points with >= 98 % of tracks on unchanged clusters (1 of 4 scanned) | 7 (median 7) / 8 (median 7) |
| prompt, |eta| 1.8-2.4, pT 2-5 GeV | 250.8 ± 3.0 | 250.0 ± 3.0 | 244.0 ± 2.9 | interval only: 244.0 um (covariance forecast) to 250.8 um (measured stand-in); straight line, informational only: 250.0 um; fewer than 3 fine-step points with >= 98 % of tracks on unchanged clusters (1 of 4 scanned) | 5 (median 5) / 5 (median 5) |
| prompt, |eta| 1.8-2.4, pT >= 5 GeV | 116.4 ± 5.6 | 116.3 ± 5.3 | 107.4 ± 5.2 | no measurable sensitivity to the x step: network value = measured 116.4 um; fewer than 3 fine-step points with >= 98 % of tracks on unchanged clusters (1 of 4 scanned) | 6 (median 5) / 8 (median 6) |
| prompt, |eta| 1.1-2.4, pT 2-5 GeV | 162.6 ± 1.6 | 161.2 ± 1.6 | 156.9 ± 1.5 | interval only: 156.9 um (covariance forecast) to 162.6 um (measured stand-in); straight line, informational only: 161.2 um; fewer than 3 fine-step points with >= 98 % of tracks on unchanged clusters (1 of 4 scanned) | 5 (median 5) / 5 (median 5) |
| prompt, |eta| 1.1-2.4, pT >= 5 GeV | 67.7 ± 2.1 | 63.8 ± 2.4 | 59.3 ± 1.9 | interval only: 59.3 um (covariance forecast) to 67.7 um (measured stand-in); straight line, informational only: 63.8 um; fewer than 3 fine-step points with >= 98 % of tracks on unchanged clusters (1 of 4 scanned) | 6 (median 6) / 8 (median 7) |

AAAA, bending-angle only, float: covariance forecast d0 34.6 ± 0.2 µm (measured 35.5 ± 0.2), z0 77.6 ± 0.7 µm (measured 84.1 ± 0.8).

#### AAAI: d0 against the y resolution

Points of the straight line: network_float, down_y_7b, down_y_8b, down_y_9b, down_y_10b. Below the 98 % same-clusters rule: down_y_7b (same clusters as network, float: 0.950); down_y_8b (same clusters as network, float: 0.972).

| cell | measured upper bound [µm] | form A, straight line [µm] | form B, covariance forecast [µm] | reading by the plan's rule | bits needed at the network's base, model (form A / form B denominators; sub-area bits) |
|---|---|---|---|---|---|
| prompt, all | 35.6 ± 0.2 | 35.1 ± 0.2 | 34.7 ± 0.2 | interval only: 34.7 um (covariance forecast) to 35.6 um (measured stand-in); straight line, informational only: 35.1 um; fewer than 3 fine-step points with >= 98 % of tracks on unchanged clusters (2 of 4 scanned) | 7 (median 7) / 7 (median 7) |
| prompt, |eta| 0-1.1, pT 2-5 GeV | 27.1 ± 0.2 | 26.6 ± 0.2 | 26.3 ± 0.2 | interval only: 26.3 um (covariance forecast) to 27.1 um (measured stand-in); straight line, informational only: 26.6 um; fewer than 3 fine-step points with >= 98 % of tracks on unchanged clusters (2 of 4 scanned) | 8 (median 7) / 8 (median 8) |
| prompt, |eta| 0-1.1, pT >= 5 GeV | 13.5 ± 0.3 | 12.9 ± 0.3 | 12.0 ± 0.3 | interval only: 12.0 um (covariance forecast) to 13.5 um (measured stand-in); straight line, informational only: 12.9 um; fewer than 3 fine-step points with >= 98 % of tracks on unchanged clusters (2 of 4 scanned) | 9 (median 8) / 10 (median 10) |
| prompt, |eta| 1.1-1.8, pT 2-5 GeV | 41.0 ± 0.4 | 40.6 ± 0.4 | 40.3 ± 0.4 | interval only: 40.3 um (covariance forecast) to 41.0 um (measured stand-in); straight line, informational only: 40.6 um; fewer than 3 fine-step points with >= 98 % of tracks on unchanged clusters (2 of 4 scanned) | 7 (median 7) / 7 (median 7) |
| prompt, |eta| 1.1-1.8, pT >= 5 GeV | 18.6 ± 0.6 | 18.0 ± 0.7 | 16.8 ± 0.5 | interval only: 16.8 um (covariance forecast) to 18.6 um (measured stand-in); straight line, informational only: 18.0 um; fewer than 3 fine-step points with >= 98 % of tracks on unchanged clusters (2 of 4 scanned) | 8 (median 8) / 10 (median 9) |
| prompt, |eta| 1.8-2.4, pT 2-5 GeV | 60.4 ± 0.6 | 60.0 ± 0.6 | 59.4 ± 0.6 | interval only: 59.4 um (covariance forecast) to 60.4 um (measured stand-in); straight line, informational only: 60.0 um; fewer than 3 fine-step points with >= 98 % of tracks on unchanged clusters (2 of 4 scanned) | 7 (median 7) / 7 (median 7) |
| prompt, |eta| 1.8-2.4, pT >= 5 GeV | 26.0 ± 1.3 | 25.4 ± 1.3 | 24.2 ± 1.2 | interval only: 24.2 um (covariance forecast) to 26.0 um (measured stand-in); straight line, informational only: 25.4 um; fewer than 3 fine-step points with >= 98 % of tracks on unchanged clusters (2 of 4 scanned) | 8 (median 8) / 9 (median 8) |
| prompt, |eta| 1.1-2.4, pT 2-5 GeV | 48.9 ± 0.4 | 48.6 ± 0.4 | 48.1 ± 0.4 | interval only: 48.1 um (covariance forecast) to 48.9 um (measured stand-in); straight line, informational only: 48.6 um; fewer than 3 fine-step points with >= 98 % of tracks on unchanged clusters (2 of 4 scanned); significant curvature (-2.4 sd) | 7 (median 7) / 7 (median 7) |
| prompt, |eta| 1.1-2.4, pT >= 5 GeV | 21.1 ± 0.6 | 20.3 ± 0.6 | 19.3 ± 0.6 | interval only: 19.3 um (covariance forecast) to 21.1 um (measured stand-in); straight line, informational only: 20.3 um; fewer than 3 fine-step points with >= 98 % of tracks on unchanged clusters (2 of 4 scanned) | 8 (median 8) / 9 (median 9) |

#### AAAI: z0 against the x resolution

Points of the straight line: network_float, down_x_5b, down_x_6b, down_x_7b, down_x_8b. Below the 98 % same-clusters rule: down_x_5b (same clusters as network, float: 0.921); down_x_6b (same clusters as network, float: 0.953); down_x_7b (same clusters as network, float: 0.974).

| cell | measured upper bound [µm] | form A, straight line [µm] | form B, covariance forecast [µm] | reading by the plan's rule | bits needed at the network's base, model (form A / form B denominators; sub-area bits) |
|---|---|---|---|---|---|
| prompt, all | 84.1 ± 0.7 | 81.6 ± 0.7 | 77.6 ± 0.7 | interval only: 77.6 um (covariance forecast) to 84.1 um (measured stand-in); straight line, informational only: 81.6 um; fewer than 3 fine-step points with >= 98 % of tracks on unchanged clusters (1 of 4 scanned) | 6 (median 6) / 6 (median 6) |
| prompt, |eta| 0-1.1, pT 2-5 GeV | 45.4 ± 0.3 | 42.7 ± 0.3 | 38.9 ± 0.2 | interval only: 38.9 um (covariance forecast) to 45.4 um (measured stand-in); straight line, informational only: 42.7 um; fewer than 3 fine-step points with >= 98 % of tracks on unchanged clusters (1 of 4 scanned) | 6 (median 6) / more than 8 (median more than 8) |
| prompt, |eta| 0-1.1, pT >= 5 GeV | 30.0 ± 0.7 | 26.3 ± 0.7 | 21.6 ± 0.5 | interval only: 21.6 um (covariance forecast) to 30.0 um (measured stand-in); straight line, informational only: 26.3 um; fewer than 3 fine-step points with >= 98 % of tracks on unchanged clusters (1 of 4 scanned) | 7 (median 7) / more than 8 (median more than 8) |
| prompt, |eta| 1.1-1.8, pT 2-5 GeV | 100.3 ± 0.9 | 98.1 ± 1.0 | 95.9 ± 0.9 | interval only: 95.9 um (covariance forecast) to 100.3 um (measured stand-in); straight line, informational only: 98.1 um; fewer than 3 fine-step points with >= 98 % of tracks on unchanged clusters (1 of 4 scanned) | 6 (median 6) / 6 (median 6) |
| prompt, |eta| 1.1-1.8, pT >= 5 GeV | 44.4 ± 2.0 | 40.8 ± 1.9 | 38.1 ± 1.7 | interval only: 38.1 um (covariance forecast) to 44.4 um (measured stand-in); straight line, informational only: 40.8 um; fewer than 3 fine-step points with >= 98 % of tracks on unchanged clusters (1 of 4 scanned) | 7 (median 7) / more than 8 (median 8) |
| prompt, |eta| 1.8-2.4, pT 2-5 GeV | 262.9 ± 3.0 | 261.7 ± 2.9 | 255.7 ± 2.9 | interval only: 255.7 um (covariance forecast) to 262.9 um (measured stand-in); straight line, informational only: 261.7 um; fewer than 3 fine-step points with >= 98 % of tracks on unchanged clusters (1 of 4 scanned) | 5 (median 5) / 5 (median 5) |
| prompt, |eta| 1.8-2.4, pT >= 5 GeV | 117.2 ± 6.6 | 115.1 ± 6.8 | 106.0 ± 6.0 | interval only: 106.0 um (covariance forecast) to 117.2 um (measured stand-in); straight line, informational only: 115.1 um; fewer than 3 fine-step points with >= 98 % of tracks on unchanged clusters (1 of 4 scanned) | 6 (median 6) / more than 8 (median 7) |
| prompt, |eta| 1.1-2.4, pT 2-5 GeV | 164.1 ± 1.5 | 162.3 ± 1.6 | 158.3 ± 1.5 | interval only: 158.3 um (covariance forecast) to 164.1 um (measured stand-in); straight line, informational only: 162.3 um; fewer than 3 fine-step points with >= 98 % of tracks on unchanged clusters (1 of 4 scanned) | 5 (median 5) / 5 (median 5) |
| prompt, |eta| 1.1-2.4, pT >= 5 GeV | 66.5 ± 2.0 | 62.8 ± 2.3 | 57.9 ± 1.7 | interval only: 57.9 um (covariance forecast) to 66.5 um (measured stand-in); straight line, informational only: 62.8 um; fewer than 3 fine-step points with >= 98 % of tracks on unchanged clusters (1 of 4 scanned) | 6 (median 6) / more than 8 (median 7) |

AAAI, bending-angle only, float: covariance forecast d0 34.8 ± 0.2 µm (measured 35.7 ± 0.2), z0 78.2 ± 0.7 µm (measured 84.8 ± 0.7).

#### IAAA: d0 against the y resolution

Points of the straight line: network_float, down_y_7b, down_y_8b, down_y_9b, down_y_10b. Below the 98 % same-clusters rule: down_y_7b (same clusters as network, float: 0.974).

| cell | measured upper bound [µm] | form A, straight line [µm] | form B, covariance forecast [µm] | reading by the plan's rule | bits needed at the network's base, model (form A / form B denominators; sub-area bits) |
|---|---|---|---|---|---|
| prompt, all | 81.7 ± 0.4 | 81.3 ± 0.5 | 80.0 ± 0.4 | model: 81.3 um, band 79.6-81.7 um; measured upper bound 81.7 um | 7 (median 6) / 7 (median 7) |
| prompt, |eta| 0-1.1, pT 2-5 GeV | 58.3 ± 0.3 | 57.7 ± 0.4 | 57.2 ± 0.3 | model: 57.7 um, band 56.9-58.0 um; measured upper bound 58.3 um | 7 (median 7) / 7 (median 7) |
| prompt, |eta| 0-1.1, pT >= 5 GeV | 25.9 ± 0.6 | 24.9 ± 0.6 | 23.2 ± 0.5 | model: 24.9 um, band 22.7-25.5 um; measured upper bound 25.9 um | 8 (median 8) / 9 (median 9) |
| prompt, |eta| 1.1-1.8, pT 2-5 GeV | 100.5 ± 1.1 | 100.0 ± 0.9 | 99.8 ± 1.1 | model: 100.0 um, band 98.5-100.9 um; measured upper bound 100.5 um | 6 (median 6) / 6 (median 6) |
| prompt, |eta| 1.1-1.8, pT >= 5 GeV | 42.2 ± 1.5 | 40.7 ± 1.6 | 40.8 ± 1.4 | model: 40.7 um, band 39.2-42.4 um; measured upper bound 42.2 um | 8 (median 8) / 8 (median 8) |
| prompt, |eta| 1.8-2.4, pT 2-5 GeV | 142.3 ± 1.5 | 141.7 ± 1.5 | 137.0 ± 1.4 | interval only: 137.0 um (covariance forecast) to 142.3 um (measured stand-in); straight line, informational only: 141.7 um; the two model values are further apart (4.73 um) than the measured change over the fit points (4.25 um) | 6 (median 6) / 7 (median 7) |
| prompt, |eta| 1.8-2.4, pT >= 5 GeV | 74.2 ± 3.5 | 73.9 ± 3.9 | 64.8 ± 3.1 | interval only: 64.8 um (covariance forecast) to 74.2 um (measured stand-in); straight line, informational only: 73.9 um; the two model values are further apart (9.15 um) than the measured change over the fit points (9.03 um) | 8 (median 8) / more than 10 (median more than 10) |
| prompt, |eta| 1.1-2.4, pT 2-5 GeV | 118.6 ± 0.9 | 118.1 ± 0.9 | 116.4 ± 0.8 | model: 118.1 um, band 115.6-119.0 um; measured upper bound 118.6 um | 6 (median 6) / 6 (median 6) |
| prompt, |eta| 1.1-2.4, pT >= 5 GeV | 53.8 ± 1.9 | 52.8 ± 2.2 | 49.7 ± 1.8 | model: 52.8 um, band 47.5-54.5 um; measured upper bound 53.8 um | 8 (median 8) / 9 (median 8) |

#### IAAA: z0 against the x resolution

Points of the straight line: network_float, down_x_5b, down_x_6b, down_x_7b, down_x_8b. Below the 98 % same-clusters rule: down_x_5b (same clusters as network, float: 0.957); down_x_6b (same clusters as network, float: 0.975).

| cell | measured upper bound [µm] | form A, straight line [µm] | form B, covariance forecast [µm] | reading by the plan's rule | bits needed at the network's base, model (form A / form B denominators; sub-area bits) |
|---|---|---|---|---|---|
| prompt, all | 183.2 ± 1.6 | 180.4 ± 1.7 | 172.9 ± 1.5 | interval only: 172.9 um (covariance forecast) to 183.2 um (measured stand-in); straight line, informational only: 180.4 um; fewer than 3 fine-step points with >= 98 % of tracks on unchanged clusters (2 of 4 scanned) | 5 (median 5) / 6 (median 6) |
| prompt, |eta| 0-1.1, pT 2-5 GeV | 80.8 ± 0.5 | 78.0 ± 0.5 | 74.9 ± 0.5 | interval only: 74.9 um (covariance forecast) to 80.8 um (measured stand-in); straight line, informational only: 78.0 um; fewer than 3 fine-step points with >= 98 % of tracks on unchanged clusters (2 of 4 scanned) | 6 (median 6) / 6 (median 6) |
| prompt, |eta| 0-1.1, pT >= 5 GeV | 42.9 ± 1.0 | 37.8 ± 1.1 | 33.0 ± 0.7 | interval only: 33.0 um (covariance forecast) to 42.9 um (measured stand-in); straight line, informational only: 37.8 um; fewer than 3 fine-step points with >= 98 % of tracks on unchanged clusters (2 of 4 scanned) | 7 (median 7) / more than 8 (median more than 8) |
| prompt, |eta| 1.1-1.8, pT 2-5 GeV | 234.6 ± 2.5 | 232.1 ± 2.5 | 230.4 ± 2.5 | interval only: 230.4 um (covariance forecast) to 234.6 um (measured stand-in); straight line, informational only: 232.1 um; fewer than 3 fine-step points with >= 98 % of tracks on unchanged clusters (2 of 4 scanned) | 5 (median 5) / 5 (median 5) |
| prompt, |eta| 1.1-1.8, pT >= 5 GeV | 101.9 ± 5.0 | 96.5 ± 5.2 | 93.2 ± 4.6 | interval only: 93.2 um (covariance forecast) to 101.9 um (measured stand-in); straight line, informational only: 96.5 um; fewer than 3 fine-step points with >= 98 % of tracks on unchanged clusters (2 of 4 scanned) | 6 (median 6) / 7 (median 7) |
| prompt, |eta| 1.8-2.4, pT 2-5 GeV | 581.7 ± 6.0 | 568.6 ± 6.5 | 538.3 ± 5.5 | interval only: 538.3 um (covariance forecast) to 581.7 um (measured stand-in); straight line, informational only: 568.6 um; fewer than 3 fine-step points with >= 98 % of tracks on unchanged clusters (2 of 4 scanned) | 6 (median 6) / 6 (median 6) |
| prompt, |eta| 1.8-2.4, pT >= 5 GeV | 296.2 ± 13.6 | 275.1 ± 14.9 | 242.3 ± 11.1 | interval only: 242.3 um (covariance forecast) to 296.2 um (measured stand-in); straight line, informational only: 275.1 um; fewer than 3 fine-step points with >= 98 % of tracks on unchanged clusters (2 of 4 scanned) | 7 (median 6) / more than 8 (median more than 8) |
| prompt, |eta| 1.1-2.4, pT 2-5 GeV | 379.9 ± 3.5 | 373.2 ± 3.5 | 369.9 ± 3.4 | interval only: 369.9 um (covariance forecast) to 379.9 um (measured stand-in); straight line, informational only: 373.2 um; fewer than 3 fine-step points with >= 98 % of tracks on unchanged clusters (2 of 4 scanned) | 5 (median 5) / 6 (median 5) |
| prompt, |eta| 1.1-2.4, pT >= 5 GeV | 168.5 ± 6.2 | 164.0 ± 6.5 | 149.0 ± 5.4 | interval only: 149.0 um (covariance forecast) to 168.5 um (measured stand-in); straight line, informational only: 164.0 um; fewer than 3 fine-step points with >= 98 % of tracks on unchanged clusters (2 of 4 scanned) | 6 (median 6) / more than 8 (median more than 8) |

IAAA, bending-angle only, float: covariance forecast d0 80.1 ± 0.4 µm (measured 81.8 ± 0.4), z0 173.8 ± 1.4 µm (measured 184.1 ± 1.5).


![near full resolution](results/ptcap/fig/near_full_{s}.png)

![near full resolution](results/ptcap/fig/near_full_{s}.png)

![near full resolution](results/ptcap/fig/near_full_{s}.png)

## 8. Flags

- AAAA: d0 or z0 pull RMS outside 1 ± 0.15 in 16 quantization scenario × quantity cases (the baseline's own pulls are outside; see conclusions).
- AAAA: unquantized, no cluster limit, new angle table: z0 better than 'unquantized, no cluster limit' by more than 2 sd in prompt, |eta| 1.1-1.8, pT >= 5 GeV (ratio 0.966 [0.961, 0.991])
- AAAI: d0 or z0 pull RMS outside 1 ± 0.15 in 16 quantization scenario × quantity cases (the baseline's own pulls are outside; see conclusions).
- IAAA: d0 or z0 pull RMS outside 1 ± 0.15 in 8 quantization scenario × quantity cases (the baseline's own pulls are outside; see conclusions).
- AAAA, outside the fixed points: x F / y F / alpha 0 / beta F, all clusters sent: d0 better than "bending-angle only, float (F/F/0/F)" by more than its band (ratio 0.989 [0.988, 0.990], 9.6 sd)
- AAAA, outside the fixed points: x F / y F / alpha 0 / beta F, all clusters sent: z0 better than "bending-angle only, float (F/F/0/F)" by more than its band (ratio 0.987 [0.986, 0.989], 8.2 sd)
- AAAA, outside the fixed points: x F / y F / alpha 3b / beta F: d0 better than "network, float" by more than its band (ratio 0.998 [0.997, 0.999], 2.2 sd)
- AAAA, outside the fixed points: x F / y F / alpha 4b / beta F: d0 better than "network, float" by more than its band (ratio 0.998 [0.998, 0.999], 2.3 sd)
- AAAA, outside the fixed points: x F / y F / alpha 6b / beta F: d0 better than "network, float" by more than its band (ratio 0.999 [0.999, 1.000], 2.1 sd)
- AAAA, outside the fixed points: x F / y F / alpha F / beta 5b: d0 better than "network, float" by more than its band (ratio 0.998 [0.998, 0.999], 2.8 sd)
- AAAA, outside the fixed points: x F / y F / alpha F / beta 5b: z0 better than "network, float" by more than its band (ratio 0.998 [0.997, 0.999], 2.5 sd)
- AAAA, outside the fixed points: x F / y F / alpha F / beta 6b: d0 better than "network, float" by more than its band (ratio 0.999 [0.999, 1.000], 2.7 sd)
- AAAA, outside the fixed points: x 600um / y F / alpha F / beta F: d0 better than "network, float" by more than its band (ratio 0.992 [0.991, 0.995], 3.7 sd)
- AAAA, outside the fixed points: x 300um / y F / alpha F / beta F: d0 better than "network, float" by more than its band (ratio 0.990 [0.988, 0.992], 5.7 sd)
- AAAA, outside the fixed points: x 150um / y F / alpha F / beta F: d0 better than "network, float" by more than its band (ratio 0.988 [0.987, 0.990], 7.2 sd)
- AAAA, outside the fixed points: x 75um / y F / alpha F / beta F: d0 better than "network, float" by more than its band (ratio 0.993 [0.993, 0.996], 4.5 sd)
- AAAA, outside the fixed points: x 37.5um / y F / alpha F / beta F: d0 better than "network, float" by more than its band (ratio 0.996 [0.995, 0.997], 3.9 sd)
- AAAA, outside the fixed points: x 9.375um / y F / alpha F / beta F: d0 better than "network, float" by more than its band (ratio 0.998 [0.998, 0.999], 2.5 sd)
- AAAA, outside the fixed points: x F / y 600um / alpha F / beta F: d0 pull RMS 1.26 outside 1 ± 0.15 and further out than its float anchor (1.22)
- AAAA, outside the fixed points: x F / y F / alpha 0 / beta F, position errors scaled to the network (forecast): d0 pull RMS 1.26 outside 1 ± 0.15 and further out than its float anchor (1.22)
- AAAA, outside the fixed points: x F / y F / alpha 0 / beta F, position errors scaled to the network (forecast): z0 pull RMS 1.35 outside 1 ± 0.15 and further out than its float anchor (1.23)
- AAAA, outside the fixed points: x F / y F / alpha F / beta F, position errors scaled to the network (forecast): d0 pull RMS 1.26 outside 1 ± 0.15 and further out than its float anchor (1.22)
- AAAA, outside the fixed points: x F / y F / alpha F / beta F, position errors scaled to the network (forecast): z0 pull RMS 1.35 outside 1 ± 0.15 and further out than its float anchor (1.23)
- AAAA, outside the fixed points: x F / y F / alpha F / beta F, all clusters sent: d0 better than "network, float" by more than its band (ratio 0.988 [0.987, 0.989], 10.7 sd)
- AAAA, outside the fixed points: x F / y F / alpha F / beta F, all clusters sent: z0 better than "network, float" by more than its band (ratio 0.987 [0.986, 0.989], 7.7 sd)
- AAAA, outside the fixed points: x 150um / y F / alpha F / beta F, Gaussian noise in place of quantization: d0 better than "network, float" by more than its band (ratio 0.990 [0.989, 0.992], 5.8 sd)
- AAAA, outside the fixed points: x 37.5um / y F / alpha F / beta F, Gaussian noise in place of quantization: d0 better than "network, float" by more than its band (ratio 0.997 [0.996, 0.998], 3.3 sd)
- AAAA, outside the fixed points: x 150um / y 2.34375um / alpha 4b / beta 4b: d0 better than "network, float" by more than its band (ratio 0.988 [0.987, 0.991], 5.6 sd)
- AAAA, outside the fixed points: x 150um / y 1.17188um / alpha 4b / beta 4b: d0 better than "network, float" by more than its band (ratio 0.987 [0.985, 0.990], 6.0 sd)
- AAAA, outside the fixed points: x 150um / y 4.6875um / alpha 4b / beta 4b: d0 better than "network, float" by more than its band (ratio 0.993 [0.991, 0.996], 3.1 sd)
- AAAA, outside the fixed points: x 150um / y F / alpha 4b / beta 4b: d0 better than "network, float" by more than its band (ratio 0.987 [0.986, 0.989], 7.1 sd)
- AAAI, outside the fixed points: x F / y F / alpha 0 / beta F, all clusters sent: d0 better than "bending-angle only, float (F/F/0/F)" by more than its band (ratio 0.988 [0.987, 0.989], 11.2 sd)
- AAAI, outside the fixed points: x F / y F / alpha 0 / beta F, all clusters sent: z0 better than "bending-angle only, float (F/F/0/F)" by more than its band (ratio 0.985 [0.983, 0.986], 9.9 sd)
- AAAI, outside the fixed points: x F / y F / alpha 4b / beta F: d0 better than "network, float" by more than its band (ratio 0.998 [0.997, 0.999], 2.4 sd)
- AAAI, outside the fixed points: x F / y F / alpha 6b / beta F: d0 better than "network, float" by more than its band (ratio 0.999 [0.999, 1.000], 2.0 sd)
- AAAI, outside the fixed points: x F / y F / alpha F / beta 6b: d0 better than "network, float" by more than its band (ratio 0.999 [0.998, 0.999], 2.7 sd)
- AAAI, outside the fixed points: x 600um / y F / alpha F / beta F: d0 better than "network, float" by more than its band (ratio 0.995 [0.993, 0.997], 2.6 sd)
- AAAI, outside the fixed points: x 300um / y F / alpha F / beta F: d0 better than "network, float" by more than its band (ratio 0.990 [0.989, 0.993], 5.2 sd)
- AAAI, outside the fixed points: x 150um / y F / alpha F / beta F: d0 better than "network, float" by more than its band (ratio 0.991 [0.990, 0.993], 5.4 sd)
- AAAI, outside the fixed points: x 75um / y F / alpha F / beta F: d0 better than "network, float" by more than its band (ratio 0.994 [0.993, 0.996], 4.5 sd)
- AAAI, outside the fixed points: x 37.5um / y F / alpha F / beta F: d0 better than "network, float" by more than its band (ratio 0.998 [0.997, 0.999], 2.1 sd)
- AAAI, outside the fixed points: x 18.75um / y F / alpha F / beta F: d0 better than "network, float" by more than its band (ratio 0.998 [0.998, 1.000], 2.1 sd)
- AAAI, outside the fixed points: x 9.375um / y F / alpha F / beta F: d0 better than "network, float" by more than its band (ratio 0.999 [0.998, 0.999], 2.4 sd)
- AAAI, outside the fixed points: x F / y F / alpha 0 / beta F, position errors scaled to the network (forecast): d0 pull RMS 1.26 outside 1 ± 0.15 and further out than its float anchor (1.22)
- AAAI, outside the fixed points: x F / y F / alpha 0 / beta F, position errors scaled to the network (forecast): z0 pull RMS 1.36 outside 1 ± 0.15 and further out than its float anchor (1.22)
- AAAI, outside the fixed points: x F / y F / alpha F / beta F, position errors scaled to the network (forecast): d0 pull RMS 1.26 outside 1 ± 0.15 and further out than its float anchor (1.22)
- AAAI, outside the fixed points: x F / y F / alpha F / beta F, position errors scaled to the network (forecast): z0 pull RMS 1.35 outside 1 ± 0.15 and further out than its float anchor (1.22)
- AAAI, outside the fixed points: x F / y F / alpha F / beta F, all clusters sent: d0 better than "network, float" by more than its band (ratio 0.987 [0.986, 0.989], 10.3 sd)
- AAAI, outside the fixed points: x F / y F / alpha F / beta F, all clusters sent: z0 better than "network, float" by more than its band (ratio 0.985 [0.984, 0.987], 9.7 sd)
- AAAI, outside the fixed points: x 150um / y F / alpha F / beta F, Gaussian noise in place of quantization: d0 better than "network, float" by more than its band (ratio 0.992 [0.991, 0.995], 4.6 sd)
- AAAI, outside the fixed points: x 37.5um / y F / alpha F / beta F, Gaussian noise in place of quantization: d0 better than "network, float" by more than its band (ratio 0.997 [0.996, 0.998], 2.8 sd)
- AAAI, outside the fixed points: x 150um / y 2.34375um / alpha 4b / beta 4b: d0 better than "network, float" by more than its band (ratio 0.993 [0.992, 0.996], 3.2 sd)
- AAAI, outside the fixed points: x 150um / y 1.17188um / alpha 4b / beta 4b: d0 better than "network, float" by more than its band (ratio 0.992 [0.990, 0.994], 4.0 sd)
- AAAI, outside the fixed points: x 150um / y 4.6875um / alpha 4b / beta 4b: d0 better than "network, float" by more than its band (ratio 0.993 [0.992, 0.996], 3.1 sd)
- AAAI, outside the fixed points: x 150um / y F / alpha 4b / beta 4b: d0 better than "network, float" by more than its band (ratio 0.991 [0.989, 0.993], 5.2 sd)
- IAAA, outside the fixed points: x F / y F / alpha 4b / beta F: z0 better than "network, float" by more than its band (ratio 0.997 [0.997, 0.999], 2.2 sd)
- IAAA, outside the fixed points: x F / y 9.375um / alpha F / beta F: z0 better than "network, float" by more than its band (ratio 0.997 [0.996, 0.999], 2.2 sd)
- IAAA, outside the fixed points: x F / y F / alpha 0 / beta F, position errors scaled to the network (forecast): d0 pull RMS 1.17 outside 1 ± 0.15 and further out than its float anchor (1.14)
- IAAA, outside the fixed points: x F / y F / alpha 0 / beta F, position errors scaled to the network (forecast): z0 pull RMS 1.28 outside 1 ± 0.15 and further out than its float anchor (1.19)
- IAAA, outside the fixed points: x F / y F / alpha F / beta F, position errors scaled to the network (forecast): d0 pull RMS 1.17 outside 1 ± 0.15 and further out than its float anchor (1.14)
- IAAA, outside the fixed points: x F / y F / alpha F / beta F, position errors scaled to the network (forecast): z0 pull RMS 1.28 outside 1 ± 0.15 and further out than its float anchor (1.19)
- IAAA, outside the fixed points: x F / y 37.5um / alpha F / beta F, Gaussian noise in place of quantization: z0 better than "network, float" by more than its band (ratio 0.995 [0.994, 0.998], 2.1 sd)

## 9. Limitations

- The angles are placeholders: the barrel-trained PixelAV network stands in on the discs as well; clusters without angle truth keep the CNN stand-in, judged with the network's narrower errors. Nothing here is a statement about the angle quality of the real sensor.
- A particle's secondary clusters (delta rays, fragments) carry the parent's true angle plus a residual, so no angle can reject them here; a real network would not report the parent's direction for them.
- The simulated sensors are 25 × 100 µm, 150 µm thick; the SmartPixels sensor is 12.5 × 50 µm, 100 µm thick. Occupancy and merging are those of the simulated sensor.
- At most three clusters per 2.4 mm sub-area are sent, the three of highest pT, the pT taken from the bending angle assuming d0 = 0; clusters straddling a sub-area edge are not modelled.
- Position and angle residuals of one cluster are uncorrelated here (they are correlated in the network).
- Skip prices, seed model and material scale are today's in every quantization scenario; the one bound on the skip price was not run.
- v3's window already loses correct clusters in every quantization scenario; quantization scenarios with quantized positions widen it by the quantization variance and recover some.
- Results are in-sample with respect to the v3 calibrations, the angle ranges and the angle table (500 scan events; ranges and tables fitted on all ten files).
- Positions are built on today's rec-hit positions: near full resolution the measured numbers are an upper bound and the network's own position resolution enters only through the model reading.
- Whether a refit with one angle (the bending-angle-only quantization scenarios) is implementable in a real system is doubtful; they are for comparison only.
- Prompt track collection only: the extended (displaced-capable) collection the taggers read was not run, so the displaced-track rows are those of the prompt collection.
- The d0-sign gate was dropped by the physicist (2026-11-11) as redundant with the first check; a same-sign share is a sanity number only.
- Nothing downstream of the track is rebuilt: no particle flow, jets or tagger numbers.
- First check, accepted by the physicist in the form "cluster choice with cluster-table inputs, arithmetic with CMSSW float positions": the nano's cluster table keeps 16 mantissa bits of the positions, which leaves one window-edge disagreement and an effect of at most 0.026 σ on the state, common to every quantization scenario.
- Forced refits use the clusters "unquantized, no cluster limit" accepted even where the cap of three would not have sent them; in capped quantization scenarios the hit-choice effect therefore includes the cap.

## 10. Not run

- Skip price re-derived at the 16-bit point (needs the cut fit; a separate run).
- The direct network-position point above 50 GeV (helix + drawn network position residual).
- The extended (displaced-capable) track collection in the replay (everything here is the prompt collection).
- The track-MVA heads (deployed heads scored, heads retrained per quantization scenario).
- The parametrization (correctionlib file per detector scenario, PLAN 7b).
- Bits-needed readings in the 12-cell split (only the prompt total, the six design cells and the pooled forward cells are read); the "both refit" view (the refit fraction is 0.997-1.000 in every fixed-point quantization scenario).
- Stale or pending launch checks of the implementation (planted defects, bit-equal rerun of a unit): see ~/smartpixels/scratch_local/spixbits/RESUME.md.

## 11. Files

- `results/fixed_points.json`, `results/scans.json`, `results/near_full.json`: all numbers, with the list of quantization scenarios complete, partial and missing when they were made.
- `results/fixed_points_<detector scenario>.md`, `results/fixed_points_cross.md`, `results/scans_<detector scenario>.md`, `results/near_full.md`: tables.
- `results/fig/*.png`, `*.svg`: figures (matplotlib defaults).
- Code: `ngtagger-train-spixbits/eval_refitq/spixbits/analysis/` (core.py summaries and bootstrap per quantization scenario; fixed_points.py; scans.py; near_full.py; readme.py; run_all.py).
- Scan outputs and their schema: `~/smartpixels/scratch_local/spixbits/` (units/, SCHEMA.md, RESUME.md, arms.json). This document was made from the units in `/Volumes/WDMac/smartpixels_scratch/spixbits/prompt_v2/units`.
