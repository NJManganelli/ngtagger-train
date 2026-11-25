# SmartPixels output bits and the L1 track refit: results (first scan, cap of three chosen at random)

**Record of the first scan** (the cap of three clusters per sub-area chosen at random). The final write-up of the study, with the cap ranked by pT from the bending angle, is `README_ptcap.md`; the two scans are compared on the same tracks in `results/compare_ptcap_vs_first_scan.md`.

Made 2026-11-13 00:14 CST (machine-local time) from the scan units that existed then. The scan was complete. Specification: `PLAN.md`. Re-make at any time: `python eval_refitq/spixbits/analysis/run_all.py` in the worktree `ngtagger-train-spixbits` (branch `spixbits`).

| detector scenario | quantization scenarios complete on all five scan files (of 114) | quantization scenarios present on some files only |
|---|---|---|
| AAAA | 114 | 0 |
| AAAI | 114 | 0 |
| IAAA | 114 | 0 |

Conventions. Everything is in the SmartPixels frame: **x** along the 50 µm pitch (z in the barrel, radial on discs; drives z0), **y** along the 12.5 µm pitch (r-φ; drives d0), **α** the angle along x, **β** the angle along y, the bending angle. An allocation is written x/y/α/β in bits; F = float, 0 = not sent. Positions are an offset inside the 2.4 mm sub-area (or the 9.6 mm whole sensor, which has the step of a sub-area code with two bits fewer). Widths are 68 % of |delivered − true| about zero, in µm, on a fixed population (outer-tracker tracks of the prompt refitted collection with a tracking particle, pT ≥ 2 GeV, |η| < 2.4; a track whose refit does not run keeps its outer-tracker values). Scan files 5, 7, 8, 9, 10 (500 TTbar events per detector scenario). Bands: paired bootstrap by event, 1,000 replicas, the same event weights in every quantization scenario and detector scenario. **Results are in-sample and the angles are placeholders** (the network on barrel and discs, a CNN stand-in for clusters without angle truth).

## 1. Headline

Prompt tracks, 68 % half-width in µm (ratio to "unquantized, no cluster limit" of the same detector scenario). In-sample; placeholder angles.

| quantization scenario (x/y/α/β bits) | AAAA d0 | AAAI d0 | IAAA d0 | AAAA z0 | AAAI z0 | IAAA z0 |
|---|---|---|---|---|---|---|
| unquantized, no cluster limit (F/F/F/F) | 34.6 (1.00) | 34.6 (1.00) | 81.0 (1.00) | 82.2 (1.00) | 82.4 (1.00) | 183.1 (1.00) |
| network, float (F/F/F/F) | 35.6 (1.03) | 35.7 (1.03) | 81.7 (1.01) | 84.1 (1.02) | 84.6 (1.03) | 183.2 (1.00) |
| 4/4/4/4, sub-area (4/4/4/4) | 77.0 (2.22) | 78.6 (2.27) | 128.8 (1.59) | 117.1 (1.42) | 121.1 (1.47) | 227.7 (1.24) |
| 4/4/4/4, whole sensor (4/4/4/4) | 182.3 (5.27) | 184.3 (5.32) | 253.3 (3.13) | 252.2 (3.07) | 256.0 (3.11) | 399.9 (2.18) |
| bending-angle only 6/6/0/4, sub-area (6/6/0/4) | 43.4 (1.25) | 43.9 (1.27) | 89.4 (1.10) | 87.1 (1.06) | 88.5 (1.07) | 187.4 (1.02) |
| bending-angle only 6/6/0/4, whole sensor (6/6/0/4) | 77.5 (2.24) | 79.2 (2.29) | 129.4 (1.60) | 118.1 (1.44) | 122.3 (1.48) | 229.5 (1.25) |
| bending-angle only, float (F/F/0/F) (F/F/0/F) | 35.6 (1.03) | 35.8 (1.03) | 81.8 (1.01) | 84.4 (1.03) | 85.3 (1.04) | 184.2 (1.01) |

AAAA, the eleven 16-bit allocations ordered by d0 width (d0 / z0 in µm): 8/8/0/0 (x 9.375 µm, y 9.375 µm): 36.6 / 85.2; 4/7/2/3 (x 150 µm, y 18.75 µm): 37.3 / 116.1; 5/7/2/2 (x 75 µm, y 18.75 µm): 37.6 / 94.8; 6/7/0/3 (x 37.5 µm, y 18.75 µm): 37.7 / 87.4; 7/7/0/2 (x 18.75 µm, y 18.75 µm): 37.9 / 85.7; 4/6/3/3 (x 150 µm, y 37.5 µm): 43.0 / 116.7; 5/6/2/3 (x 75 µm, y 37.5 µm): 43.1 / 94.4; 6/6/2/2 (x 37.5 µm, y 37.5 µm): 43.4 / 87.3; bending-angle only 6/6/0/4, sub-area: 43.4 / 87.1; 5/5/3/3 (x 75 µm, y 75 µm): 54.9 / 94.6; 4/4/4/4, sub-area: 77.0 / 117.1.

AAAI, the eleven 16-bit allocations ordered by d0 width (d0 / z0 in µm): 8/8/0/0 (x 9.375 µm, y 9.375 µm): 36.7 / 86.5; 4/7/2/3 (x 150 µm, y 18.75 µm): 37.7 / 120.3; 5/7/2/2 (x 75 µm, y 18.75 µm): 37.8 / 96.4; 6/7/0/3 (x 37.5 µm, y 18.75 µm): 38.0 / 88.6; 7/7/0/2 (x 18.75 µm, y 18.75 µm): 38.1 / 86.3; 4/6/3/3 (x 150 µm, y 37.5 µm): 43.4 / 119.9; 5/6/2/3 (x 75 µm, y 37.5 µm): 43.6 / 96.3; 6/6/2/2 (x 37.5 µm, y 37.5 µm): 43.7 / 88.5; bending-angle only 6/6/0/4, sub-area: 43.9 / 88.5; 5/5/3/3 (x 75 µm, y 75 µm): 55.4 / 96.2; 4/4/4/4, sub-area: 78.6 / 121.1.

IAAA, the eleven 16-bit allocations ordered by d0 width (d0 / z0 in µm): 8/8/0/0 (x 9.375 µm, y 9.375 µm): 83.1 / 186.5; 4/7/2/3 (x 150 µm, y 18.75 µm): 83.6 / 231.2; 6/7/0/3 (x 37.5 µm, y 18.75 µm): 83.9 / 188.5; 5/7/2/2 (x 75 µm, y 18.75 µm): 84.0 / 198.9; 7/7/0/2 (x 18.75 µm, y 18.75 µm): 84.2 / 186.1; 4/6/3/3 (x 150 µm, y 37.5 µm): 89.3 / 229.9; 5/6/2/3 (x 75 µm, y 37.5 µm): 89.4 / 198.7; bending-angle only 6/6/0/4, sub-area: 89.4 / 187.4; 6/6/2/2 (x 37.5 µm, y 37.5 µm): 89.7 / 187.9; 5/5/3/3 (x 75 µm, y 75 µm): 102.6 / 197.2; 4/4/4/4, sub-area: 128.8 / 227.7.

Bits needed to stay within +10 % of "network, float", one output at a time with the others float (sub-area bits for positions; whole sensor = +2): prompt total / design number over six prompt cells.

| output (read on) | AAAA | AAAI | IAAA |
|---|---|---|---|
| y (d0) | 7 (median 7) / 9 | 7 (median 7) / 9 | 6 (median 6) / 8 |
| x (z0) | 6 (median 6) / 7 | 6 (median 6) / 7 | 5 (median 5) / 7 |
| β, bending angle (d0) | not sent passes / not sent | not sent passes / not sent | not sent passes / not sent |
| α (z0) | not sent passes / not sent | not sent passes / not sent | not sent passes / not sent |

## 1a. Conclusions

**What a coarse cluster costs (prompt tracks, 68 % half-width, against the reference with nothing quantized and no cluster limit).**
- 16-bit cluster 4/4/4/4 with positions inside the 2.4 mm sub-area (150 µm steps): d0 AAAA: 35 → 77 µm (× 2.22); AAAI: 35 → 79 µm (× 2.27); IAAA: 81 → 129 µm (× 1.59). z0 AAAA: 82 → 117 µm (× 1.42); AAAI: 82 → 121 µm (× 1.47); IAAA: 183 → 228 µm (× 1.24).
- The same 4/4/4/4 over the whole 9.6 mm sensor (600 µm steps): d0 AAAA: 35 → 182 µm (× 5.27); AAAI: 35 → 184 µm (× 5.32); IAAA: 81 → 253 µm (× 3.13). z0 AAAA: 82 → 252 µm (× 3.07); AAAI: 82 → 256 µm (× 3.11); IAAA: 183 → 400 µm (× 2.18).
- Bending-angle only 6/6/0/4 inside the sub-area (37.5 µm steps, no α): d0 AAAA: 35 → 43 µm (× 1.25); AAAI: 35 → 44 µm (× 1.27); IAAA: 81 → 89 µm (× 1.10). z0 AAAA: 82 → 87 µm (× 1.06); AAAI: 82 → 88 µm (× 1.07); IAAA: 183 → 187 µm (× 1.02). Over the whole sensor (150 µm steps): d0 AAAA: 35 → 78 µm (× 2.24); AAAI: 35 → 79 µm (× 2.29); IAAA: 81 → 129 µm (× 1.60).
- The cost is largest where today's resolution is best: central tracks with pT ≥ 5 GeV lose the largest factor (cell tables below); in IAAA, where today's d0 width is already 2.3 × that of AAAA, the same steps cost a smaller factor.

**Why it moves: precision, not hit choice.**
- With the clusters held to those "unquantized, no cluster limit" accepted, 4/4/4/4 already gives × 2.21 in d0 (AAAA); letting the refit choose its own clusters adds × 1.005. On the whole sensor the hit-choice part is × 1.036 and the wrong-cluster share on the innermost surface rises from 2.3 % to 6.5 %.
- Coarser positions do not lose the correct cluster more often: the search window is widened by the quantization variance, and the correct cluster on the innermost surface is attached on 90.6 % of tracks with float positions and 92.5 % at 4/4/4/4 (AAAA).

**The network's angles at float precision change little.**
- "network, float" against "unquantized, no cluster limit": d0 AAAA: × 1.03; AAAI: × 1.03; IAAA: × 1.01; z0 AAAA: × 1.02; AAAI: × 1.03; IAAA: × 1.00. In AAAA the position error without cluster size alone gives × 1.013 in d0, and the cap of three clusters per sub-area removes 2.1 % of the correct clusters on barrel layer 1. The new angle-table recipe alone changes nothing measurable (× 1.001).
- Dropping α at float precision (bending-angle only, float): d0 AAAA: × 1.001; AAAI: × 1.004; IAAA: × 1.001 against "network, float". These angles are placeholders (the network on barrel and discs, a CNN stand-in for clusters without angle truth): this is reported, not a statement about the real sensor.

**One output at a time (bits needed to stay within +10 % of "network, float", today's position base).**
- y (12.5 µm pitch, read on d0): AAAA: prompt total 7 (median 7); design number over six cells 9, with the forward |η| ranges pooled 9; AAAI: prompt total 7 (median 7); design number over six cells 9, with the forward |η| ranges pooled 9; IAAA: prompt total 6 (median 6); design number over six cells 8, with the forward |η| ranges pooled 8 (sub-area bits; whole sensor = +2).
- x (50 µm pitch, read on z0): AAAA: prompt total 6 (median 6); design number over six cells 7, with the forward |η| ranges pooled 7; AAAI: prompt total 6 (median 6); design number over six cells 7, with the forward |η| ranges pooled 7; IAAA: prompt total 5 (median 5); design number over six cells 7, with the forward |η| ranges pooled 7 (sub-area bits; whole sensor = +2).
- β, the bending angle (read on d0): AAAA: prompt total not sent passes; design number over six cells not sent, with the forward |η| ranges pooled not sent; AAAI: prompt total not sent passes; design number over six cells not sent, with the forward |η| ranges pooled not sent; IAAA: prompt total not sent passes; design number over six cells not sent, with the forward |η| ranges pooled not sent.
- α (read on z0): AAAA: prompt total not sent passes; design number over six cells not sent, with the forward |η| ranges pooled not sent; AAAI: prompt total not sent passes; design number over six cells not sent, with the forward |η| ranges pooled not sent; IAAA: prompt total not sent passes; design number over six cells not sent, with the forward |η| ranges pooled not sent.
- Reading of the angle rows: with float positions, the 68 % widths of prompt tracks move by well under 1 % whether α or β is sent at 2-7 bits or not at all, so the +10 % rule passes even for "not sent". This is a statement about this replay and this quantity only: the angles are placeholders, the skip prices are not re-derived, and the widths of prompt tracks are not where angles are expected to act (hit choice, tails, displaced tracks and the track-MVA heads; the scan tables give attachment, wrong-cluster shares and tails per point). It is reported, not a case for dropping an angle.
- y down-scan, AAAA, d0 ÷ "network, float": 600 µm × 4.88, 300 µm × 3.24, 150 µm × 2.18, 75 µm × 1.55, 37.5 µm × 1.22, 18.8 µm × 1.06, 9.38 µm × 1.02, 4.69 µm × 1.01, 2.34 µm × 1.00.
- x down-scan, AAAA, z0 ÷ "network, float": 600 µm × 2.88, 300 µm × 1.91, 150 µm × 1.39, 75 µm × 1.13, 37.5 µm × 1.04, 18.8 µm × 1.01, 9.38 µm × 1.00.
- beta down-scan, AAAA, d0 ÷ "network, float": not sent × 1.001, 2 bits × 1.000, 3 bits × 1.000, 4 bits × 0.999, 5 bits × 0.999, 6 bits × 0.999, 7 bits × 0.999.
- alpha down-scan, AAAA, z0 ÷ "network, float": not sent × 1.004, 2 bits × 1.002, 3 bits × 1.001, 4 bits × 0.999, 5 bits × 1.000, 6 bits × 1.000, 7 bits × 1.000.

**Up from the 4/4/4/4 floor, one output at a time towards the unquantized limit, the other three held at 4 bits (bits needed to stay within +10 % of the finest scanned value of the same output; this scan has no unquantized end point).**
- y (read on d0): AAAA: prompt total 7 (median 7); design number over six cells 9; AAAI: prompt total 7 (median 7); design number over six cells 9; IAAA: prompt total 6 (median 6); design number over six cells 8.
- x (read on z0): AAAA: prompt total 6 (median 6); design number over six cells 7; AAAI: prompt total 6 (median 6); design number over six cells 7; IAAA: prompt total 5 (median 5); design number over six cells 7.
- β (read on d0): AAAA: prompt total not sent passes; design number over six cells not sent; AAAI: prompt total not sent passes; design number over six cells not sent; IAAA: prompt total not sent passes; design number over six cells not sent.
- α (read on z0): AAAA: prompt total not sent passes; design number over six cells not sent; AAAI: prompt total not sent passes; design number over six cells not sent; IAAA: prompt total not sent passes; design number over six cells not sent.
- y up-scan, AAAA, d0 in µm: 600 µm: 176.8, 300 µm: 115.5, 150 µm: 77.0, 75 µm: 54.6, 37.5 µm: 42.9, 18.8 µm: 37.3, 9.38 µm: 35.8, 4.69 µm: 35.4, 2.34 µm: 35.2.
- x up-scan, AAAA, z0 in µm: 600 µm: 243.2, 300 µm: 161.2, 150 µm: 117.1, 75 µm: 95.9, 37.5 µm: 88.8, 18.8 µm: 86.8, 9.38 µm: 86.5.
- beta up-scan, AAAA, d0 in µm: not sent: 77.1, 2 bits: 77.1, 3 bits: 77.0, 4 bits: 77.0, 5 bits: 77.0, 6 bits: 77.0, 7 bits: 76.9.
- alpha up-scan, AAAA, z0 in µm: not sent: 118.1, 2 bits: 117.9, 3 bits: 117.6, 4 bits: 117.1, 5 bits: 116.9, 6 bits: 117.1, 7 bits: 117.1.

**Bending-angle-only family (from 6/6/0/4; comparison only, a one-angle refit may not be implementable).**
- AAAA: bits needed against "bending-angle only, float": β (x = y at 6 bits) more than 7 bits (ratio at 7 bits 1.216, upper 90 % bound 1.223); x = y (β at 4 bits) for d0 7 (median 7), for z0 6 (median 6). d0 by β bits: 2: 43.5 µm, 3: 43.3 µm, 4: 43.4 µm, 5: 43.3 µm, 6: 43.3 µm, 7: 43.3 µm; d0 by x = y bits: 4: 77.5 µm, 5: 55.0 µm, 6: 43.4 µm, 7: 37.8 µm, 8: 36.3 µm.
- AAAI: bits needed against "bending-angle only, float": β (x = y at 6 bits) more than 7 bits (ratio at 7 bits 1.224, upper 90 % bound 1.230); x = y (β at 4 bits) for d0 7 (median 7), for z0 6 (median 6). d0 by β bits: 2: 43.9 µm, 3: 43.8 µm, 4: 43.9 µm, 5: 43.8 µm, 6: 43.8 µm, 7: 43.8 µm; d0 by x = y bits: 4: 79.2 µm, 5: 55.7 µm, 6: 43.9 µm, 7: 38.0 µm, 8: 36.4 µm.
- IAAA: bits needed against "bending-angle only, float": β (x = y at 6 bits) 4 (median 2); x = y (β at 4 bits) for d0 6 (median 6), for z0 5 (median 5). d0 by β bits: 2: 89.8 µm, 3: 89.5 µm, 4: 89.4 µm, 5: 89.5 µm, 6: 89.5 µm, 7: 89.5 µm; d0 by x = y bits: 4: 129.4 µm, 5: 102.9 µm, 6: 89.4 µm, 7: 83.7 µm, 8: 82.5 µm.
- The β reading is taken against a reference with float positions, so "more than 7 bits" there measures the 37.5 µm position steps of the family, which no number of β bits can recover; the d0 values by β bits show what β itself changes.

**Controls.**
- AAAA, d0 (z0) of the control ÷ its base quantization scenario: v3 window unchanged at 4/4/4/4 × 1.004 (× 1.006), at 6/6/0/4 × 1.001 (× 1.003); flagged angles unusable at 4/4/4/4 × 1.000 (× 1.002), at 6/6/0/4 × 1.001 (× 1.002); all clusters sent: network, float × 0.984 (× 0.982), 4/4/4/4 × 0.987 (× 0.985), 4/4/4/4 whole sensor × 0.988 (× 0.985); one global angle range at 4/4/4/4 × 1.002 (× 0.998); no angles at all with float positions ÷ network, float × 1.008 (× 1.012).
- AAAA, Gaussian noise against quantization at equal single-hit variance (RMS on forced refits): no comparison beyond max(3 %, 3 sd).
- AAAI, d0 (z0) of the control ÷ its base quantization scenario: v3 window unchanged at 4/4/4/4 × 1.003 (× 1.006), at 6/6/0/4 × 1.002 (× 1.003); flagged angles unusable at 4/4/4/4 × 1.001 (× 1.002), at 6/6/0/4 × 1.000 (× 1.001); all clusters sent: network, float × 0.984 (× 0.979), 4/4/4/4 × 0.988 (× 0.983), 4/4/4/4 whole sensor × 0.989 (× 0.985); one global angle range at 4/4/4/4 × 1.003 (× 1.002); no angles at all with float positions ÷ network, float × 1.013 (× 1.018).
- AAAI, Gaussian noise against quantization at equal single-hit variance (RMS on forced refits): no comparison beyond max(3 %, 3 sd).
- IAAA, d0 (z0) of the control ÷ its base quantization scenario: v3 window unchanged at 4/4/4/4 × 1.003 (× 1.003), at 6/6/0/4 × 1.001 (× 1.002); flagged angles unusable at 4/4/4/4 × 1.000 (× 0.998), at 6/6/0/4 × 1.001 (× 1.002); all clusters sent: network, float × 0.999 (× 0.999), 4/4/4/4 × 0.999 (× 0.998), 4/4/4/4 whole sensor × 0.999 (× 0.999); one global angle range at 4/4/4/4 × 1.002 (× 1.000); no angles at all with float positions ÷ network, float × 1.008 (× 1.017).
- IAAA, Gaussian noise against quantization at equal single-hit variance (RMS on forced refits): no comparison beyond max(3 %, 3 sd).

**b/c daughters with pT ≥ 5 GeV: is the d0 loss of "network, float" the cap of three clusters per sub-area?**
- AAAA: d0 ÷ "unquantized, no cluster limit" in that cell: network, float 1.121 [1.088, 1.154] (17.5 µm against 15.6 µm); network, float with all clusters sent 1.051 [1.031, 1.077]; unquantized, no cluster limit, size-blind 1.014 [1.002, 1.037]; network, float on forced clusters 1.028. All sent ÷ capped: 0.938 [0.922, 0.959]. For pT 2-5 GeV: network, float 1.030 [1.016, 1.067], all clusters sent 1.000 [0.984, 1.018].
- AAAI: d0 ÷ "unquantized, no cluster limit" in that cell: network, float 1.109 [1.076, 1.134] (17.5 µm against 15.8 µm); network, float with all clusters sent 1.043 [1.024, 1.069]; unquantized, no cluster limit, size-blind 1.025 [1.014, 1.052]; network, float on forced clusters 1.022. All sent ÷ capped: 0.941 [0.930, 0.963]. For pT 2-5 GeV: network, float 1.050 [1.016, 1.069], all clusters sent 0.995 [0.974, 1.015].
- IAAA: d0 ÷ "unquantized, no cluster limit" in that cell: network, float 0.987 [0.974, 1.017] (32.7 µm against 33.1 µm); network, float with all clusters sent 0.979 [0.964, 1.004]; unquantized, no cluster limit, size-blind 0.963 [0.951, 0.989]; network, float on forced clusters 0.983. All sent ÷ capped: 0.991 [0.982, 0.997]. For pT 2-5 GeV: network, float 1.024 [0.998, 1.043], all clusters sent 1.013 [0.986, 1.028].

**Allocations with 16 bits.**
- AAAA: smallest d0 width: 8/8/0/0 (x 9.375 µm, y 9.375 µm) (36.6 µm, × 1.06 of unquantized, no cluster limit; best in 100 % of replicas); smallest z0 width: 8/8/0/0 (x 9.375 µm, y 9.375 µm) (85.2 µm, × 1.04; best in 96 % of replicas).
- AAAI: smallest d0 width: 8/8/0/0 (x 9.375 µm, y 9.375 µm) (36.7 µm, × 1.06 of unquantized, no cluster limit; best in 100 % of replicas); smallest z0 width: 7/7/0/2 (x 18.75 µm, y 18.75 µm) (86.3 µm, × 1.05; best in 64 % of replicas).
- IAAA: smallest d0 width: 8/8/0/0 (x 9.375 µm, y 9.375 µm) (83.1 µm, × 1.03 of unquantized, no cluster limit; best in 94 % of replicas); smallest z0 width: 7/7/0/2 (x 18.75 µm, y 18.75 µm) (186.1 µm, × 1.02; best in 80 % of replicas).
- AAAA, one global angle range ÷ per-link ranges over the 10 allocations with angles: d0 0.999 to 1.003, z0 0.998 to 1.004 (largest d0 change: 5/6/2/3 (x 75 µm, y 37.5 µm)).
- AAAI, one global angle range ÷ per-link ranges over the 10 allocations with angles: d0 0.999 to 1.005, z0 1.001 to 1.005 (largest d0 change: 6/6/2/2 (x 37.5 µm, y 37.5 µm)).
- IAAA, one global angle range ÷ per-link ranges over the 10 allocations with angles: d0 0.999 to 1.003, z0 0.997 to 1.005 (largest d0 change: 4/7/2/3 (x 150 µm, y 18.75 µm)).

**Near full resolution (the network's positions are better than today's, which cannot be emulated by adding noise).**
- AAAA: d0 against y: interval only: 34.8 um (covariance forecast) to 35.6 um (measured stand-in); straight line, informational only: 35.2 um. z0 against x: interval only: 77.7 um (covariance forecast) to 84.1 um (measured stand-in); straight line, informational only: 81.9 um.
- AAAI: d0 against y: interval only: 34.8 um (covariance forecast) to 35.7 um (measured stand-in); straight line, informational only: 35.3 um. z0 against x: interval only: 78.1 um (covariance forecast) to 84.6 um (measured stand-in); straight line, informational only: 82.2 um.
- IAAA: d0 against y: model: 81.3 um, band 79.6-81.8 um; measured upper bound 81.7 um. z0 against x: interval only: 173.0 um (covariance forecast) to 183.2 um (measured stand-in); straight line, informational only: 180.4 um.

**Honesty of the errors.**
- Correct-hit pull RMS is inside 1 ± 0.15 in every fixed-point quantization scenario with all surfaces pooled; on the discs the angle pulls of "unquantized, no cluster limit" are 0.79 (β) and 0.83 (α) in AAAA, outside the range (with the network's angles: 0.96 and 0.86). The d0 and z0 pull RMS are outside 1 ± 0.15 already in "unquantized, no cluster limit" (AAAA: d0 1.18, z0 1.22; AAAI: d0 1.17, z0 1.21; IAAA: d0 1.11, z0 1.19) and every quantization scenario inherits this; by the letter of the plan every one carries the flag, so the flag does not single one out.

## 2. Fixed points

#### Fixed points across detector scenarios, prompt tracks: 68 % half-width in µm (ratio to "unquantized, no cluster limit" of the same detector scenario ± bootstrap sd)

| quantization scenario | x/y/α/β bits | AAAA d0 | AAAI d0 | IAAA d0 | AAAA z0 | AAAI z0 | IAAA z0 |
|---|---|---|---|---|---|---|---|
| unquantized, no cluster limit | F/F/F/F | 34.6 (1.000 ± 0.000) | 34.6 (1.000 ± 0.000) | 81.0 (1.000 ± 0.000) | 82.2 (1.000 ± 0.000) | 82.4 (1.000 ± 0.000) | 183.1 (1.000 ± 0.000) |
| unquantized, no cluster limit, size-blind | F/F/F/F | 35.1 (1.013 ± 0.002) | 35.2 (1.016 ± 0.002) | 81.6 (1.007 ± 0.002) | 82.7 (1.006 ± 0.002) | 83.3 (1.011 ± 0.002) | 184.0 (1.005 ± 0.002) |
| unquantized, no cluster limit, new angle table | F/F/F/F | 34.6 (1.001 ± 0.001) | 34.6 (1.000 ± 0.001) | 81.5 (1.006 ± 0.002) | 82.3 (1.001 ± 0.002) | 82.4 (1.000 ± 0.002) | 183.9 (1.004 ± 0.002) |
| network, float | F/F/F/F | 35.6 (1.029 ± 0.003) | 35.7 (1.030 ± 0.003) | 81.7 (1.008 ± 0.003) | 84.1 (1.023 ± 0.004) | 84.6 (1.027 ± 0.004) | 183.2 (1.000 ± 0.004) |
| 4/4/4/4, sub-area | 4/4/4/4 | 77.0 (2.224 ± 0.013) | 78.6 (2.270 ± 0.012) | 128.8 (1.589 ± 0.009) | 117.1 (1.425 ± 0.010) | 121.1 (1.469 ± 0.010) | 227.7 (1.244 ± 0.008) |
| 4/4/4/4, whole sensor | 4/4/4/4 | 182.3 (5.268 ± 0.031) | 184.3 (5.320 ± 0.031) | 253.3 (3.125 ± 0.019) | 252.2 (3.067 ± 0.024) | 256.0 (3.106 ± 0.024) | 399.9 (2.184 ± 0.016) |
| bending-angle only 6/6/0/4, sub-area | 6/6/0/4 | 43.4 (1.253 ± 0.006) | 43.9 (1.266 ± 0.006) | 89.4 (1.103 ± 0.005) | 87.1 (1.059 ± 0.005) | 88.5 (1.074 ± 0.006) | 187.4 (1.023 ± 0.005) |
| bending-angle only 6/6/0/4, whole sensor | 6/6/0/4 | 77.5 (2.240 ± 0.012) | 79.2 (2.287 ± 0.012) | 129.4 (1.596 ± 0.009) | 118.1 (1.437 ± 0.010) | 122.3 (1.484 ± 0.010) | 229.5 (1.253 ± 0.008) |
| bending-angle only, float (F/F/0/F) | F/F/0/F | 35.6 (1.029 ± 0.003) | 35.8 (1.034 ± 0.003) | 81.8 (1.010 ± 0.003) | 84.4 (1.027 ± 0.004) | 85.3 (1.035 ± 0.004) | 184.2 (1.006 ± 0.003) |

Run 2026-11-13 00:14 CST; scan files [5, 7, 8, 9, 10]; in-sample; the angles are placeholders.

#### AAAA: fixed points, prompt tracks (n = 73,135 of 84,148 in the population; 500 events)

Widths: 68 % of |delivered − true| about zero, µm, ± bootstrap sd. Ratios with 68 % paired bootstrap bands. x = along the 50 µm pitch (z in the barrel, drives z0); y = along the 12.5 µm pitch (r-φ, drives d0); β = bending angle.

| quantization scenario | x/y/α/β bits | d0 [µm] | z0 [µm] | d0 ÷ unquantized, no cluster limit | z0 ÷ unquantized, no cluster limit | d0 ÷ network, float | z0 ÷ network, float | refit fraction |
|---|---|---|---|---|---|---|---|---|
| unquantized, no cluster limit | F/F/F/F | 34.6 ± 0.2 | 82.2 ± 0.7 | 1.000 [1.000, 1.000] | 1.000 [1.000, 1.000] | 0.972 [0.970, 0.975] | 0.978 [0.975, 0.982] | 0.9997 |
| unquantized, no cluster limit, size-blind | F/F/F/F | 35.1 ± 0.2 | 82.7 ± 0.7 | 1.013 [1.011, 1.015] | 1.006 [1.005, 1.009] | 0.985 [0.983, 0.987] | 0.984 [0.982, 0.988] | 0.9997 |
| unquantized, no cluster limit, new angle table | F/F/F/F | 34.6 ± 0.2 | 82.3 ± 0.7 | 1.001 [0.999, 1.002] | 1.001 [0.999, 1.003] | 0.973 [0.970, 0.975] | 0.979 [0.976, 0.983] | 0.9997 |
| network, float | F/F/F/F | 35.6 ± 0.2 | 84.1 ± 0.7 | 1.029 [1.026, 1.031] | 1.023 [1.018, 1.026] | 1.000 [1.000, 1.000] | 1.000 [1.000, 1.000] | 0.9997 |
| 4/4/4/4, sub-area | 4/4/4/4 | 77.0 ± 0.3 | 117.1 ± 0.7 | 2.224 [2.211, 2.235] | 1.425 [1.415, 1.435] | 2.162 [2.150, 2.172] | 1.393 [1.384, 1.404] | 0.9997 |
| 4/4/4/4, whole sensor | 4/4/4/4 | 182.3 ± 0.7 | 252.2 ± 1.2 | 5.268 [5.235, 5.295] | 3.067 [3.043, 3.090] | 5.120 [5.091, 5.146] | 2.999 [2.976, 3.026] | 0.9999 |
| bending-angle only 6/6/0/4, sub-area | 6/6/0/4 | 43.4 ± 0.2 | 87.1 ± 0.7 | 1.253 [1.248, 1.258] | 1.059 [1.054, 1.065] | 1.218 [1.213, 1.223] | 1.036 [1.031, 1.042] | 0.9997 |
| bending-angle only 6/6/0/4, whole sensor | 6/6/0/4 | 77.5 ± 0.3 | 118.1 ± 0.7 | 2.240 [2.228, 2.253] | 1.437 [1.427, 1.447] | 2.178 [2.167, 2.189] | 1.405 [1.397, 1.416] | 0.9997 |
| bending-angle only, float (F/F/0/F) | F/F/0/F | 35.6 ± 0.2 | 84.4 ± 0.8 | 1.029 [1.027, 1.032] | 1.027 [1.023, 1.031] | 1.001 [1.000, 1.002] | 1.004 [1.003, 1.007] | 0.9997 |
| outer tracker only (no refit: the five-parameter track fed into the refit) | – | 587.6 ± 3.8 | 2183.2 ± 12.2 | – | – | – | – | – |

Outer-tracker track alone, same prompt tracks and definitions (corrected 2026-11-17: its d0 is a measurement, the track is a five-parameter fit): prompt share with |d0 − truth| > 100 µm 0.8443 ± 0.0014; d0 pull RMS 1.62, z0 pull RMS 1.32 (within ±5; shares beyond 5: 0.023, 0.019; median σ(d0) 351 µm, σ(z0) 1626 µm); b/c daughters against prompt, area under the curve: by |d0| 0.450 ± 0.006, by |d0|/σ(d0) 0.624 ± 0.006 (true |d0| < 200 µm: 0.364 ± 0.007, 0.550 ± 0.007). d0 residual = track minus particle, the two in the same sign convention (checked on the 1,872 tracks with |true d0| > 3 mm: correlation +0.75, same sign for 93 %).

Why it moved, and honesty of the errors. Precision effect = the quantization scenario's measurements and errors on the clusters "unquantized, no cluster limit" accepted, ÷ "unquantized, no cluster limit". Hit-choice effect = free-running ÷ that (in quantization scenarios with the cap of three clusters per sub-area it includes the cap). Attachment = share of prompt tracks with a crossing cluster on their innermost visited surface that accepted it. Pull RMS within ±5; hit pulls are the innovation pulls of accepted crossing clusters, all surfaces.

| quantization scenario | d0 precision | d0 hit choice | z0 precision | z0 hit choice | correct cluster attached, innermost | same clusters as unquantized, no cluster limit | hit pull RMS y / x / β / α | d0 pull RMS | z0 pull RMS |
|---|---|---|---|---|---|---|---|---|---|
| unquantized, no cluster limit | 1.000 [1.000, 1.000] | 1.000 [1.000, 1.000] | 1.000 [1.000, 1.000] | 1.000 [1.000, 1.000] | 0.9266 ± 0.0011 | 1.000 | 0.93 / 0.97 / 0.99 / 1.00 | 1.18 | 1.22 |
| unquantized, no cluster limit, size-blind | 1.017 [1.015, 1.019] | 0.996 [0.995, 0.997] | 1.007 [1.006, 1.010] | 0.999 [0.998, 1.000] | 0.9250 ± 0.0011 | 0.962 | 0.94 / 0.97 / 0.99 / 1.00 | 1.22 | 1.23 |
| unquantized, no cluster limit, new angle table | 1.000 [1.000, 1.000] | 1.001 [0.999, 1.002] | 1.000 [1.000, 1.000] | 1.001 [0.999, 1.003] | 0.9247 ± 0.0011 | 0.849 | 0.93 / 0.97 / 1.02 / 1.00 | 1.18 | 1.22 |
| network, float | 1.017 [1.015, 1.019] | 1.012 [1.009, 1.014] | 1.007 [1.006, 1.010] | 1.015 [1.010, 1.017] | 0.9058 ± 0.0012 | 0.711 | 0.94 / 0.97 / 1.06 / 0.99 | 1.22 | 1.22 |
| 4/4/4/4, sub-area | 2.214 [2.203, 2.227] | 1.005 [1.002, 1.006] | 1.425 [1.415, 1.435] | 1.000 [0.997, 1.002] | 0.9245 ± 0.0012 | 0.672 | 0.96 / 0.98 / 1.05 / 0.99 | 1.13 | 1.16 |
| 4/4/4/4, whole sensor | 5.085 [5.055, 5.114] | 1.036 [1.032, 1.038] | 2.958 [2.937, 2.984] | 1.037 [1.033, 1.039] | 0.9140 ± 0.0012 | 0.610 | 0.98 / 0.99 / 1.05 / 0.98 | 1.16 | 1.16 |
| bending-angle only 6/6/0/4, sub-area | 1.241 [1.235, 1.245] | 1.010 [1.008, 1.012] | 1.051 [1.047, 1.057] | 1.007 [1.004, 1.010] | 0.9108 ± 0.0012 | 0.699 | 0.95 / 0.97 / 1.05 / not used | 1.19 | 1.21 |
| bending-angle only 6/6/0/4, whole sensor | 2.214 [2.202, 2.226] | 1.012 [1.010, 1.014] | 1.425 [1.416, 1.435] | 1.008 [1.005, 1.011] | 0.9194 ± 0.0012 | 0.668 | 0.96 / 0.98 / 1.05 / not used | 1.14 | 1.17 |
| bending-angle only, float (F/F/0/F) | 1.017 [1.015, 1.019] | 1.012 [1.010, 1.014] | 1.007 [1.006, 1.010] | 1.019 [1.015, 1.022] | 0.9046 ± 0.0013 | 0.716 | 0.94 / 0.97 / 1.05 / not used | 1.22 | 1.23 |

By cell (six prompt cells; counts 31,437, 3,211, 19,682, 1,585, 16,225, 995): width in µm and, in brackets, ratio to "unquantized, no cluster limit".

| d0 [µm] | |eta| 0-1.1, pT 2-5 GeV | |eta| 0-1.1, pT >= 5 GeV | |eta| 1.1-1.8, pT 2-5 GeV | |eta| 1.1-1.8, pT >= 5 GeV | |eta| 1.8-2.4, pT 2-5 GeV | |eta| 1.8-2.4, pT >= 5 GeV |
|---|---|---|---|---|---|---|
| unquantized, no cluster limit | 26.7 (1.000 ± 0.000) | 13.0 (1.000 ± 0.000) | 40.4 (1.000 ± 0.000) | 18.6 (1.000 ± 0.000) | 56.1 (1.000 ± 0.000) | 24.7 (1.000 ± 0.000) |
| unquantized, no cluster limit, size-blind | 26.8 (1.005 ± 0.003) | 13.2 (1.015 ± 0.014) | 41.2 (1.019 ± 0.004) | 18.8 (1.010 ± 0.020) | 57.3 (1.020 ± 0.005) | 25.5 (1.031 ± 0.021) |
| unquantized, no cluster limit, new angle table | 26.7 (1.001 ± 0.001) | 12.9 (0.996 ± 0.004) | 40.3 (0.997 ± 0.002) | 18.3 (0.986 ± 0.010) | 56.5 (1.006 ± 0.004) | 24.8 (1.006 ± 0.021) |
| network, float | 27.3 (1.026 ± 0.004) | 13.7 (1.060 ± 0.016) | 41.7 (1.030 ± 0.005) | 19.0 (1.022 ± 0.026) | 58.1 (1.035 ± 0.007) | 26.9 (1.090 ± 0.038) |
| 4/4/4/4, sub-area | 65.9 (2.472 ± 0.019) | 48.0 (3.703 ± 0.092) | 83.7 (2.069 ± 0.020) | 62.3 (3.355 ± 0.150) | 104.0 (1.854 ± 0.020) | 86.8 (3.513 ± 0.182) |
| 4/4/4/4, whole sensor | 164.7 (6.180 ± 0.053) | 127.4 (9.820 ± 0.240) | 193.5 (4.784 ± 0.046) | 154.5 (8.320 ± 0.321) | 221.1 (3.940 ± 0.049) | 188.0 (7.611 ± 0.435) |
| bending-angle only 6/6/0/4, sub-area | 35.1 (1.317 ± 0.009) | 23.3 (1.794 ± 0.034) | 49.2 (1.217 ± 0.009) | 31.1 (1.673 ± 0.059) | 65.2 (1.162 ± 0.011) | 38.0 (1.536 ± 0.069) |
| bending-angle only 6/6/0/4, whole sensor | 66.1 (2.481 ± 0.019) | 48.7 (3.751 ± 0.095) | 84.3 (2.085 ± 0.021) | 63.3 (3.410 ± 0.154) | 105.7 (1.884 ± 0.021) | 85.0 (3.443 ± 0.196) |
| bending-angle only, float (F/F/0/F) | 27.3 (1.026 ± 0.004) | 13.8 (1.065 ± 0.016) | 41.8 (1.033 ± 0.005) | 18.9 (1.018 ± 0.025) | 58.2 (1.038 ± 0.007) | 26.9 (1.090 ± 0.034) |

| z0 [µm] | |eta| 0-1.1, pT 2-5 GeV | |eta| 0-1.1, pT >= 5 GeV | |eta| 1.1-1.8, pT 2-5 GeV | |eta| 1.1-1.8, pT >= 5 GeV | |eta| 1.8-2.4, pT 2-5 GeV | |eta| 1.8-2.4, pT >= 5 GeV |
|---|---|---|---|---|---|---|
| unquantized, no cluster limit | 43.8 (1.000 ± 0.000) | 26.7 (1.000 ± 0.000) | 99.6 (1.000 ± 0.000) | 44.3 (1.000 ± 0.000) | 247.0 (1.000 ± 0.000) | 110.9 (1.000 ± 0.000) |
| unquantized, no cluster limit, size-blind | 44.0 (1.004 ± 0.002) | 27.0 (1.010 ± 0.009) | 100.7 (1.011 ± 0.004) | 44.5 (1.004 ± 0.018) | 249.8 (1.011 ± 0.004) | 109.0 (0.983 ± 0.022) |
| unquantized, no cluster limit, new angle table | 44.0 (1.003 ± 0.001) | 26.9 (1.005 ± 0.005) | 99.2 (0.996 ± 0.003) | 42.8 (0.966 ± 0.014) | 247.9 (1.003 ± 0.005) | 113.9 (1.027 ± 0.022) |
| network, float | 44.6 (1.017 ± 0.003) | 27.4 (1.026 ± 0.011) | 102.0 (1.024 ± 0.005) | 46.1 (1.040 ± 0.028) | 252.5 (1.022 ± 0.007) | 117.8 (1.062 ± 0.035) |
| 4/4/4/4, sub-area | 74.6 (1.702 ± 0.012) | 60.3 (2.255 ± 0.059) | 134.1 (1.347 ± 0.014) | 85.9 (1.940 ± 0.079) | 291.5 (1.180 ± 0.013) | 162.6 (1.465 ± 0.068) |
| 4/4/4/4, whole sensor | 183.7 (4.190 ± 0.032) | 161.7 (6.047 ± 0.164) | 280.4 (2.815 ± 0.034) | 202.0 (4.561 ± 0.208) | 478.6 (1.937 ± 0.026) | 340.8 (3.072 ± 0.169) |
| bending-angle only 6/6/0/4, sub-area | 47.9 (1.093 ± 0.006) | 30.7 (1.147 ± 0.022) | 104.3 (1.047 ± 0.008) | 51.7 (1.168 ± 0.042) | 256.3 (1.037 ± 0.008) | 120.9 (1.090 ± 0.040) |
| bending-angle only 6/6/0/4, whole sensor | 74.8 (1.706 ± 0.011) | 60.3 (2.255 ± 0.058) | 135.1 (1.357 ± 0.014) | 85.9 (1.938 ± 0.078) | 293.7 (1.189 ± 0.012) | 163.3 (1.472 ± 0.070) |
| bending-angle only, float (F/F/0/F) | 44.7 (1.019 ± 0.003) | 27.5 (1.027 ± 0.011) | 102.2 (1.027 ± 0.006) | 45.7 (1.032 ± 0.025) | 252.9 (1.024 ± 0.007) | 117.2 (1.057 ± 0.033) |

Flags:

- AAAA: unquantized, no cluster limit: d0 pull RMS 1.18 outside 1 ± 0.15
- AAAA: unquantized, no cluster limit: z0 pull RMS 1.22 outside 1 ± 0.15
- AAAA: unquantized, no cluster limit, size-blind: d0 pull RMS 1.22 outside 1 ± 0.15
- AAAA: unquantized, no cluster limit, size-blind: z0 pull RMS 1.23 outside 1 ± 0.15
- AAAA: unquantized, no cluster limit, new angle table: d0 pull RMS 1.18 outside 1 ± 0.15
- AAAA: unquantized, no cluster limit, new angle table: z0 better than 'unquantized, no cluster limit' by more than 2 sd in prompt, |eta| 1.1-1.8, pT >= 5 GeV (ratio 0.966 [0.961, 0.991])
- AAAA: unquantized, no cluster limit, new angle table: z0 pull RMS 1.22 outside 1 ± 0.15
- AAAA: network, float: d0 pull RMS 1.22 outside 1 ± 0.15
- AAAA: network, float: z0 pull RMS 1.22 outside 1 ± 0.15
- AAAA: 4/4/4/4, sub-area: z0 pull RMS 1.16 outside 1 ± 0.15
- AAAA: 4/4/4/4, whole sensor: d0 pull RMS 1.16 outside 1 ± 0.15
- AAAA: 4/4/4/4, whole sensor: z0 pull RMS 1.16 outside 1 ± 0.15
- AAAA: bending-angle only 6/6/0/4, sub-area: d0 pull RMS 1.19 outside 1 ± 0.15
- AAAA: bending-angle only 6/6/0/4, sub-area: z0 pull RMS 1.21 outside 1 ± 0.15
- AAAA: bending-angle only 6/6/0/4, whole sensor: z0 pull RMS 1.17 outside 1 ± 0.15
- AAAA: bending-angle only, float (F/F/0/F): d0 pull RMS 1.22 outside 1 ± 0.15
- AAAA: bending-angle only, float (F/F/0/F): z0 pull RMS 1.23 outside 1 ± 0.15

#### AAAI: fixed points, prompt tracks (n = 73,135 of 84,148 in the population; 500 events)

Widths: 68 % of |delivered − true| about zero, µm, ± bootstrap sd. Ratios with 68 % paired bootstrap bands. x = along the 50 µm pitch (z in the barrel, drives z0); y = along the 12.5 µm pitch (r-φ, drives d0); β = bending angle.

| quantization scenario | x/y/α/β bits | d0 [µm] | z0 [µm] | d0 ÷ unquantized, no cluster limit | z0 ÷ unquantized, no cluster limit | d0 ÷ network, float | z0 ÷ network, float | refit fraction |
|---|---|---|---|---|---|---|---|---|
| unquantized, no cluster limit | F/F/F/F | 34.6 ± 0.2 | 82.4 ± 0.7 | 1.000 [1.000, 1.000] | 1.000 [1.000, 1.000] | 0.971 [0.968, 0.973] | 0.974 [0.971, 0.978] | 0.9996 |
| unquantized, no cluster limit, size-blind | F/F/F/F | 35.2 ± 0.2 | 83.3 ± 0.7 | 1.016 [1.014, 1.018] | 1.011 [1.008, 1.013] | 0.986 [0.984, 0.988] | 0.984 [0.982, 0.988] | 0.9996 |
| unquantized, no cluster limit, new angle table | F/F/F/F | 34.6 ± 0.2 | 82.4 ± 0.7 | 1.000 [0.999, 1.001] | 1.000 [0.998, 1.002] | 0.971 [0.968, 0.973] | 0.974 [0.971, 0.978] | 0.9997 |
| network, float | F/F/F/F | 35.7 ± 0.2 | 84.6 ± 0.7 | 1.030 [1.028, 1.033] | 1.027 [1.022, 1.030] | 1.000 [1.000, 1.000] | 1.000 [1.000, 1.000] | 0.9996 |
| 4/4/4/4, sub-area | 4/4/4/4 | 78.6 ± 0.3 | 121.1 ± 0.8 | 2.270 [2.258, 2.282] | 1.469 [1.459, 1.480] | 2.203 [2.192, 2.214] | 1.430 [1.422, 1.442] | 0.9997 |
| 4/4/4/4, whole sensor | 4/4/4/4 | 184.3 ± 0.7 | 256.0 ± 1.3 | 5.320 [5.291, 5.352] | 3.106 [3.083, 3.130] | 5.163 [5.137, 5.192] | 3.024 [3.002, 3.052] | 0.9999 |
| bending-angle only 6/6/0/4, sub-area | 6/6/0/4 | 43.9 ± 0.2 | 88.5 ± 0.7 | 1.266 [1.260, 1.272] | 1.074 [1.068, 1.079] | 1.229 [1.223, 1.234] | 1.045 [1.041, 1.051] | 0.9997 |
| bending-angle only 6/6/0/4, whole sensor | 6/6/0/4 | 79.2 ± 0.3 | 122.3 ± 0.7 | 2.287 [2.275, 2.299] | 1.484 [1.474, 1.494] | 2.220 [2.208, 2.230] | 1.445 [1.436, 1.456] | 0.9997 |
| bending-angle only, float (F/F/0/F) | F/F/0/F | 35.8 ± 0.2 | 85.3 ± 0.7 | 1.034 [1.032, 1.037] | 1.035 [1.031, 1.039] | 1.004 [1.003, 1.005] | 1.008 [1.006, 1.011] | 0.9997 |
| outer tracker only (no refit: the five-parameter track fed into the refit) | – | 587.6 ± 3.8 | 2183.2 ± 12.2 | – | – | – | – | – |

Outer-tracker track alone, same prompt tracks and definitions (corrected 2026-11-17: its d0 is a measurement, the track is a five-parameter fit): prompt share with |d0 − truth| > 100 µm 0.8443 ± 0.0014; d0 pull RMS 1.62, z0 pull RMS 1.32 (within ±5; shares beyond 5: 0.023, 0.019; median σ(d0) 351 µm, σ(z0) 1626 µm); b/c daughters against prompt, area under the curve: by |d0| 0.450 ± 0.006, by |d0|/σ(d0) 0.624 ± 0.006 (true |d0| < 200 µm: 0.364 ± 0.007, 0.550 ± 0.007). d0 residual = track minus particle, the two in the same sign convention (checked on the 1,872 tracks with |true d0| > 3 mm: correlation +0.75, same sign for 93 %).

Why it moved, and honesty of the errors. Precision effect = the quantization scenario's measurements and errors on the clusters "unquantized, no cluster limit" accepted, ÷ "unquantized, no cluster limit". Hit-choice effect = free-running ÷ that (in quantization scenarios with the cap of three clusters per sub-area it includes the cap). Attachment = share of prompt tracks with a crossing cluster on their innermost visited surface that accepted it. Pull RMS within ±5; hit pulls are the innovation pulls of accepted crossing clusters, all surfaces.

| quantization scenario | d0 precision | d0 hit choice | z0 precision | z0 hit choice | correct cluster attached, innermost | same clusters as unquantized, no cluster limit | hit pull RMS y / x / β / α | d0 pull RMS | z0 pull RMS |
|---|---|---|---|---|---|---|---|---|---|
| unquantized, no cluster limit | 1.000 [1.000, 1.000] | 1.000 [1.000, 1.000] | 1.000 [1.000, 1.000] | 1.000 [1.000, 1.000] | 0.9278 ± 0.0011 | 1.000 | 0.93 / 0.97 / 0.98 / 1.00 | 1.17 | 1.21 |
| unquantized, no cluster limit, size-blind | 1.018 [1.016, 1.020] | 0.998 [0.997, 0.999] | 1.010 [1.009, 1.013] | 1.000 [0.999, 1.001] | 0.9262 ± 0.0011 | 0.970 | 0.95 / 0.97 / 0.98 / 1.00 | 1.22 | 1.22 |
| unquantized, no cluster limit, new angle table | 1.000 [1.000, 1.000] | 1.000 [0.999, 1.001] | 0.999 [0.999, 1.000] | 1.001 [0.998, 1.002] | 0.9264 ± 0.0011 | 0.858 | 0.93 / 0.97 / 1.02 / 1.00 | 1.17 | 1.21 |
| network, float | 1.018 [1.016, 1.020] | 1.012 [1.010, 1.015] | 1.011 [1.008, 1.013] | 1.016 [1.012, 1.019] | 0.9068 ± 0.0013 | 0.722 | 0.95 / 0.97 / 1.05 / 0.98 | 1.22 | 1.22 |
| 4/4/4/4, sub-area | 2.244 [2.232, 2.255] | 1.011 [1.010, 1.014] | 1.461 [1.451, 1.470] | 1.006 [1.003, 1.009] | 0.9226 ± 0.0012 | 0.687 | 0.96 / 0.98 / 1.05 / 0.98 | 1.14 | 1.16 |
| 4/4/4/4, whole sensor | 5.117 [5.089, 5.145] | 1.040 [1.037, 1.042] | 2.980 [2.955, 3.002] | 1.042 [1.040, 1.046] | 0.9093 ± 0.0013 | 0.628 | 0.98 / 0.99 / 1.04 / 0.98 | 1.17 | 1.17 |
| bending-angle only 6/6/0/4, sub-area | 1.244 [1.238, 1.249] | 1.018 [1.016, 1.020] | 1.058 [1.053, 1.062] | 1.015 [1.012, 1.018] | 0.9096 ± 0.0013 | 0.711 | 0.95 / 0.97 / 1.04 / not used | 1.19 | 1.21 |
| bending-angle only 6/6/0/4, whole sensor | 2.244 [2.232, 2.255] | 1.019 [1.017, 1.021] | 1.461 [1.451, 1.470] | 1.016 [1.014, 1.019] | 0.9159 ± 0.0012 | 0.683 | 0.96 / 0.97 / 1.04 / not used | 1.15 | 1.17 |
| bending-angle only, float (F/F/0/F) | 1.018 [1.016, 1.020] | 1.016 [1.014, 1.019] | 1.010 [1.008, 1.012] | 1.025 [1.021, 1.028] | 0.9039 ± 0.0013 | 0.727 | 0.94 / 0.97 / 1.04 / not used | 1.22 | 1.22 |

By cell (six prompt cells; counts 31,437, 3,211, 19,682, 1,585, 16,225, 995): width in µm and, in brackets, ratio to "unquantized, no cluster limit".

| d0 [µm] | |eta| 0-1.1, pT 2-5 GeV | |eta| 0-1.1, pT >= 5 GeV | |eta| 1.1-1.8, pT 2-5 GeV | |eta| 1.1-1.8, pT >= 5 GeV | |eta| 1.8-2.4, pT 2-5 GeV | |eta| 1.8-2.4, pT >= 5 GeV |
|---|---|---|---|---|---|---|
| unquantized, no cluster limit | 26.5 (1.000 ± 0.000) | 12.7 (1.000 ± 0.000) | 40.1 (1.000 ± 0.000) | 18.1 (1.000 ± 0.000) | 59.0 (1.000 ± 0.000) | 25.4 (1.000 ± 0.000) |
| unquantized, no cluster limit, size-blind | 26.7 (1.006 ± 0.003) | 13.2 (1.036 ± 0.013) | 40.8 (1.017 ± 0.004) | 18.4 (1.013 ± 0.018) | 60.1 (1.019 ± 0.005) | 26.2 (1.029 ± 0.026) |
| unquantized, no cluster limit, new angle table | 26.6 (1.003 ± 0.001) | 12.7 (0.999 ± 0.004) | 40.1 (0.999 ± 0.002) | 18.1 (0.997 ± 0.009) | 58.7 (0.995 ± 0.004) | 25.1 (0.986 ± 0.017) |
| network, float | 27.2 (1.027 ± 0.004) | 13.7 (1.076 ± 0.017) | 41.3 (1.030 ± 0.004) | 18.8 (1.036 ± 0.023) | 60.6 (1.028 ± 0.007) | 26.8 (1.054 ± 0.034) |
| 4/4/4/4, sub-area | 67.4 (2.543 ± 0.018) | 48.5 (3.812 ± 0.091) | 83.4 (2.079 ± 0.020) | 62.3 (3.438 ± 0.141) | 109.5 (1.858 ± 0.021) | 91.1 (3.582 ± 0.167) |
| 4/4/4/4, whole sensor | 167.4 (6.316 ± 0.050) | 132.4 (10.411 ± 0.290) | 192.8 (4.810 ± 0.047) | 153.8 (8.488 ± 0.303) | 227.9 (3.866 ± 0.048) | 189.9 (7.465 ± 0.353) |
| bending-angle only 6/6/0/4, sub-area | 35.2 (1.330 ± 0.009) | 23.6 (1.858 ± 0.038) | 48.9 (1.219 ± 0.009) | 30.6 (1.688 ± 0.055) | 68.3 (1.159 ± 0.011) | 39.1 (1.537 ± 0.057) |
| bending-angle only 6/6/0/4, whole sensor | 67.8 (2.558 ± 0.019) | 48.7 (3.832 ± 0.093) | 84.0 (2.095 ± 0.020) | 64.0 (3.531 ± 0.144) | 111.1 (1.885 ± 0.021) | 89.6 (3.521 ± 0.173) |
| bending-angle only, float (F/F/0/F) | 27.3 (1.031 ± 0.004) | 13.6 (1.071 ± 0.017) | 41.5 (1.036 ± 0.004) | 18.7 (1.032 ± 0.022) | 60.9 (1.032 ± 0.007) | 26.7 (1.048 ± 0.033) |

| z0 [µm] | |eta| 0-1.1, pT 2-5 GeV | |eta| 0-1.1, pT >= 5 GeV | |eta| 1.1-1.8, pT 2-5 GeV | |eta| 1.1-1.8, pT >= 5 GeV | |eta| 1.8-2.4, pT 2-5 GeV | |eta| 1.8-2.4, pT >= 5 GeV |
|---|---|---|---|---|---|---|
| unquantized, no cluster limit | 44.6 (1.000 ± 0.000) | 29.4 (1.000 ± 0.000) | 98.1 (1.000 ± 0.000) | 43.5 (1.000 ± 0.000) | 258.9 (1.000 ± 0.000) | 110.8 (1.000 ± 0.000) |
| unquantized, no cluster limit, size-blind | 44.9 (1.006 ± 0.002) | 29.4 (0.999 ± 0.009) | 99.1 (1.011 ± 0.003) | 43.2 (0.994 ± 0.018) | 260.7 (1.007 ± 0.004) | 114.0 (1.029 ± 0.021) |
| unquantized, no cluster limit, new angle table | 44.9 (1.006 ± 0.002) | 29.5 (1.004 ± 0.005) | 97.9 (0.998 ± 0.002) | 42.5 (0.977 ± 0.013) | 257.5 (0.994 ± 0.005) | 113.4 (1.023 ± 0.027) |
| network, float | 45.5 (1.021 ± 0.003) | 30.1 (1.025 ± 0.012) | 100.8 (1.027 ± 0.005) | 44.9 (1.034 ± 0.027) | 264.5 (1.021 ± 0.007) | 120.7 (1.089 ± 0.037) |
| 4/4/4/4, sub-area | 79.6 (1.786 ± 0.012) | 66.1 (2.250 ± 0.063) | 133.3 (1.359 ± 0.013) | 84.2 (1.938 ± 0.079) | 307.6 (1.188 ± 0.014) | 175.7 (1.586 ± 0.085) |
| 4/4/4/4, whole sensor | 185.4 (4.157 ± 0.032) | 164.7 (5.603 ± 0.145) | 278.9 (2.843 ± 0.031) | 201.3 (4.632 ± 0.206) | 504.3 (1.947 ± 0.024) | 350.6 (3.164 ± 0.200) |
| bending-angle only 6/6/0/4, sub-area | 49.2 (1.103 ± 0.006) | 34.2 (1.162 ± 0.023) | 103.5 (1.056 ± 0.008) | 50.0 (1.150 ± 0.039) | 268.1 (1.035 ± 0.008) | 121.5 (1.096 ± 0.047) |
| bending-angle only 6/6/0/4, whole sensor | 80.1 (1.796 ± 0.013) | 66.4 (2.259 ± 0.063) | 134.4 (1.371 ± 0.013) | 84.2 (1.936 ± 0.076) | 313.7 (1.211 ± 0.013) | 175.6 (1.585 ± 0.086) |
| bending-angle only, float (F/F/0/F) | 45.8 (1.028 ± 0.004) | 30.3 (1.030 ± 0.012) | 101.3 (1.033 ± 0.005) | 44.7 (1.029 ± 0.025) | 265.1 (1.024 ± 0.007) | 121.6 (1.097 ± 0.035) |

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
- AAAI: 4/4/4/4, whole sensor: z0 pull RMS 1.17 outside 1 ± 0.15
- AAAI: bending-angle only 6/6/0/4, sub-area: d0 pull RMS 1.19 outside 1 ± 0.15
- AAAI: bending-angle only 6/6/0/4, sub-area: z0 pull RMS 1.21 outside 1 ± 0.15
- AAAI: bending-angle only 6/6/0/4, whole sensor: z0 pull RMS 1.17 outside 1 ± 0.15
- AAAI: bending-angle only, float (F/F/0/F): d0 pull RMS 1.22 outside 1 ± 0.15
- AAAI: bending-angle only, float (F/F/0/F): z0 pull RMS 1.22 outside 1 ± 0.15

#### IAAA: fixed points, prompt tracks (n = 73,135 of 84,148 in the population; 500 events)

Widths: 68 % of |delivered − true| about zero, µm, ± bootstrap sd. Ratios with 68 % paired bootstrap bands. x = along the 50 µm pitch (z in the barrel, drives z0); y = along the 12.5 µm pitch (r-φ, drives d0); β = bending angle.

| quantization scenario | x/y/α/β bits | d0 [µm] | z0 [µm] | d0 ÷ unquantized, no cluster limit | z0 ÷ unquantized, no cluster limit | d0 ÷ network, float | z0 ÷ network, float | refit fraction |
|---|---|---|---|---|---|---|---|---|
| unquantized, no cluster limit | F/F/F/F | 81.0 ± 0.5 | 183.1 ± 1.5 | 1.000 [1.000, 1.000] | 1.000 [1.000, 1.000] | 0.992 [0.989, 0.995] | 1.000 [0.996, 1.004] | 0.9967 |
| unquantized, no cluster limit, size-blind | F/F/F/F | 81.6 ± 0.5 | 184.0 ± 1.5 | 1.007 [1.005, 1.008] | 1.005 [1.002, 1.006] | 0.998 [0.996, 1.001] | 1.004 [1.001, 1.007] | 0.9967 |
| unquantized, no cluster limit, new angle table | F/F/F/F | 81.5 ± 0.5 | 183.9 ± 1.5 | 1.006 [1.004, 1.008] | 1.004 [1.002, 1.006] | 0.998 [0.995, 1.001] | 1.004 [1.000, 1.008] | 0.9967 |
| network, float | F/F/F/F | 81.7 ± 0.5 | 183.2 ± 1.6 | 1.008 [1.005, 1.011] | 1.000 [0.996, 1.004] | 1.000 [1.000, 1.000] | 1.000 [1.000, 1.000] | 0.9966 |
| 4/4/4/4, sub-area | 4/4/4/4 | 128.8 ± 0.6 | 227.7 ± 1.5 | 1.589 [1.580, 1.597] | 1.244 [1.236, 1.251] | 1.576 [1.568, 1.585] | 1.243 [1.236, 1.251] | 0.9969 |
| 4/4/4/4, whole sensor | 4/4/4/4 | 253.3 ± 1.0 | 399.9 ± 2.6 | 3.125 [3.105, 3.143] | 2.184 [2.166, 2.198] | 3.100 [3.079, 3.118] | 2.183 [2.166, 2.198] | 0.9981 |
| bending-angle only 6/6/0/4, sub-area | 6/6/0/4 | 89.4 ± 0.4 | 187.4 ± 1.6 | 1.103 [1.098, 1.108] | 1.023 [1.019, 1.028] | 1.095 [1.090, 1.099] | 1.023 [1.019, 1.028] | 0.9967 |
| bending-angle only 6/6/0/4, whole sensor | 6/6/0/4 | 129.4 ± 0.6 | 229.5 ± 1.7 | 1.596 [1.588, 1.605] | 1.253 [1.246, 1.261] | 1.583 [1.575, 1.592] | 1.252 [1.245, 1.261] | 0.9969 |
| bending-angle only, float (F/F/0/F) | F/F/0/F | 81.8 ± 0.4 | 184.2 ± 1.5 | 1.010 [1.007, 1.012] | 1.006 [1.002, 1.009] | 1.001 [1.000, 1.003] | 1.005 [1.003, 1.008] | 0.9967 |
| outer tracker only (no refit: the five-parameter track fed into the refit) | – | 587.6 ± 3.8 | 2183.2 ± 12.2 | – | – | – | – | – |

Outer-tracker track alone, same prompt tracks and definitions (corrected 2026-11-17: its d0 is a measurement, the track is a five-parameter fit): prompt share with |d0 − truth| > 100 µm 0.8443 ± 0.0014; d0 pull RMS 1.62, z0 pull RMS 1.32 (within ±5; shares beyond 5: 0.023, 0.019; median σ(d0) 351 µm, σ(z0) 1626 µm); b/c daughters against prompt, area under the curve: by |d0| 0.450 ± 0.006, by |d0|/σ(d0) 0.624 ± 0.006 (true |d0| < 200 µm: 0.364 ± 0.007, 0.550 ± 0.007). d0 residual = track minus particle, the two in the same sign convention (checked on the 1,872 tracks with |true d0| > 3 mm: correlation +0.75, same sign for 93 %).

Why it moved, and honesty of the errors. Precision effect = the quantization scenario's measurements and errors on the clusters "unquantized, no cluster limit" accepted, ÷ "unquantized, no cluster limit". Hit-choice effect = free-running ÷ that (in quantization scenarios with the cap of three clusters per sub-area it includes the cap). Attachment = share of prompt tracks with a crossing cluster on their innermost visited surface that accepted it. Pull RMS within ±5; hit pulls are the innovation pulls of accepted crossing clusters, all surfaces.

| quantization scenario | d0 precision | d0 hit choice | z0 precision | z0 hit choice | correct cluster attached, innermost | same clusters as unquantized, no cluster limit | hit pull RMS y / x / β / α | d0 pull RMS | z0 pull RMS |
|---|---|---|---|---|---|---|---|---|---|
| unquantized, no cluster limit | 1.000 [1.000, 1.000] | 1.000 [1.000, 1.000] | 1.000 [1.000, 1.000] | 1.000 [1.000, 1.000] | 0.9460 ± 0.0010 | 1.000 | 0.92 / 0.96 / 0.98 / 1.00 | 1.11 | 1.19 |
| unquantized, no cluster limit, size-blind | 1.009 [1.007, 1.011] | 0.998 [0.996, 0.998] | 1.003 [1.001, 1.005] | 1.002 [1.000, 1.002] | 0.9451 ± 0.0010 | 0.985 | 0.93 / 0.95 / 0.98 / 1.00 | 1.14 | 1.19 |
| unquantized, no cluster limit, new angle table | 1.000 [1.000, 1.001] | 1.005 [1.004, 1.007] | 1.000 [1.000, 1.000] | 1.004 [1.002, 1.006] | 0.9428 ± 0.0010 | 0.894 | 0.92 / 0.96 / 1.02 / 1.00 | 1.12 | 1.19 |
| network, float | 1.009 [1.007, 1.011] | 0.999 [0.997, 1.001] | 1.003 [1.001, 1.005] | 0.997 [0.994, 1.000] | 0.9427 ± 0.0010 | 0.806 | 0.93 / 0.96 / 1.06 / 0.99 | 1.14 | 1.19 |
| 4/4/4/4, sub-area | 1.588 [1.580, 1.597] | 1.001 [0.998, 1.003] | 1.257 [1.250, 1.265] | 0.990 [0.986, 0.993] | 0.9513 ± 0.0010 | 0.790 | 0.96 / 0.97 / 1.06 / 0.98 | 1.08 | 1.15 |
| 4/4/4/4, whole sensor | 3.054 [3.035, 3.073] | 1.023 [1.021, 1.025] | 2.145 [2.129, 2.159] | 1.018 [1.015, 1.021] | 0.9454 ± 0.0010 | 0.749 | 0.98 / 0.98 / 1.05 / 0.98 | 1.12 | 1.12 |
| bending-angle only 6/6/0/4, sub-area | 1.108 [1.103, 1.111] | 0.996 [0.994, 0.999] | 1.024 [1.021, 1.028] | 0.999 [0.996, 1.002] | 0.9439 ± 0.0010 | 0.803 | 0.94 / 0.96 / 1.05 / not used | 1.12 | 1.18 |
| bending-angle only 6/6/0/4, whole sensor | 1.589 [1.580, 1.597] | 1.005 [1.002, 1.007] | 1.258 [1.250, 1.266] | 0.996 [0.993, 1.000] | 0.9482 ± 0.0010 | 0.789 | 0.95 / 0.96 / 1.05 / not used | 1.09 | 1.15 |
| bending-angle only, float (F/F/0/F) | 1.009 [1.007, 1.011] | 1.001 [0.998, 1.003] | 1.003 [1.001, 1.005] | 1.002 [1.000, 1.006] | 0.9406 ± 0.0010 | 0.810 | 0.93 / 0.95 / 1.06 / not used | 1.14 | 1.19 |

By cell (six prompt cells; counts 31,437, 3,211, 19,682, 1,585, 16,225, 995): width in µm and, in brackets, ratio to "unquantized, no cluster limit".

| d0 [µm] | |eta| 0-1.1, pT 2-5 GeV | |eta| 0-1.1, pT >= 5 GeV | |eta| 1.1-1.8, pT 2-5 GeV | |eta| 1.1-1.8, pT >= 5 GeV | |eta| 1.8-2.4, pT 2-5 GeV | |eta| 1.8-2.4, pT >= 5 GeV |
|---|---|---|---|---|---|---|
| unquantized, no cluster limit | 58.2 (1.000 ± 0.000) | 26.5 (1.000 ± 0.000) | 99.2 (1.000 ± 0.000) | 42.8 (1.000 ± 0.000) | 140.4 (1.000 ± 0.000) | 72.1 (1.000 ± 0.000) |
| unquantized, no cluster limit, size-blind | 58.3 (1.001 ± 0.002) | 25.7 (0.971 ± 0.017) | 99.8 (1.006 ± 0.003) | 42.6 (0.996 ± 0.014) | 141.9 (1.010 ± 0.003) | 73.5 (1.019 ± 0.022) |
| unquantized, no cluster limit, new angle table | 58.4 (1.003 ± 0.001) | 26.5 (1.000 ± 0.005) | 99.6 (1.004 ± 0.003) | 42.9 (1.004 ± 0.010) | 142.3 (1.013 ± 0.004) | 73.2 (1.016 ± 0.023) |
| network, float | 58.3 (1.002 ± 0.003) | 25.9 (0.977 ± 0.017) | 100.5 (1.013 ± 0.005) | 42.2 (0.987 ± 0.019) | 142.4 (1.014 ± 0.006) | 74.1 (1.028 ± 0.035) |
| 4/4/4/4, sub-area | 102.8 (1.765 ± 0.011) | 63.8 (2.411 ± 0.068) | 146.1 (1.473 ± 0.015) | 87.7 (2.051 ± 0.074) | 204.5 (1.456 ± 0.015) | 136.6 (1.894 ± 0.101) |
| 4/4/4/4, whole sensor | 212.4 (3.646 ± 0.026) | 144.3 (5.449 ± 0.164) | 288.0 (2.903 ± 0.030) | 199.2 (4.659 ± 0.186) | 343.2 (2.444 ± 0.029) | 247.8 (3.436 ± 0.185) |
| bending-angle only 6/6/0/4, sub-area | 66.1 (1.135 ± 0.006) | 36.0 (1.360 ± 0.035) | 106.8 (1.077 ± 0.008) | 53.4 (1.249 ± 0.040) | 152.8 (1.088 ± 0.010) | 85.1 (1.180 ± 0.063) |
| bending-angle only 6/6/0/4, whole sensor | 103.1 (1.770 ± 0.011) | 63.7 (2.405 ± 0.068) | 147.4 (1.486 ± 0.015) | 87.6 (2.049 ± 0.073) | 204.8 (1.458 ± 0.015) | 133.1 (1.845 ± 0.098) |
| bending-angle only, float (F/F/0/F) | 58.4 (1.002 ± 0.003) | 25.8 (0.973 ± 0.017) | 101.4 (1.022 ± 0.005) | 42.6 (0.997 ± 0.018) | 142.3 (1.013 ± 0.006) | 73.4 (1.017 ± 0.033) |

| z0 [µm] | |eta| 0-1.1, pT 2-5 GeV | |eta| 0-1.1, pT >= 5 GeV | |eta| 1.1-1.8, pT 2-5 GeV | |eta| 1.1-1.8, pT >= 5 GeV | |eta| 1.8-2.4, pT 2-5 GeV | |eta| 1.8-2.4, pT >= 5 GeV |
|---|---|---|---|---|---|---|
| unquantized, no cluster limit | 80.7 (1.000 ± 0.000) | 42.7 (1.000 ± 0.000) | 236.4 (1.000 ± 0.000) | 102.6 (1.000 ± 0.000) | 579.3 (1.000 ± 0.000) | 281.9 (1.000 ± 0.000) |
| unquantized, no cluster limit, size-blind | 80.9 (1.002 ± 0.002) | 42.8 (1.000 ± 0.009) | 235.9 (0.998 ± 0.002) | 103.3 (1.007 ± 0.014) | 582.4 (1.005 ± 0.004) | 289.2 (1.026 ± 0.017) |
| unquantized, no cluster limit, new angle table | 81.0 (1.003 ± 0.001) | 42.6 (0.998 ± 0.004) | 237.2 (1.003 ± 0.003) | 102.5 (1.000 ± 0.014) | 583.5 (1.007 ± 0.005) | 284.2 (1.008 ± 0.024) |
| network, float | 80.9 (1.002 ± 0.002) | 43.3 (1.013 ± 0.011) | 234.4 (0.991 ± 0.005) | 101.7 (0.991 ± 0.019) | 581.7 (1.004 ± 0.006) | 295.1 (1.047 ± 0.031) |
| 4/4/4/4, sub-area | 119.7 (1.483 ± 0.009) | 91.3 (2.136 ± 0.053) | 274.9 (1.163 ± 0.011) | 155.0 (1.511 ± 0.058) | 756.5 (1.306 ± 0.014) | 417.7 (1.482 ± 0.065) |
| 4/4/4/4, whole sensor | 243.3 (3.015 ± 0.023) | 202.0 (4.727 ± 0.130) | 447.1 (1.891 ± 0.022) | 322.6 (3.145 ± 0.142) | 1224.2 (2.113 ± 0.026) | 796.4 (2.826 ± 0.133) |
| bending-angle only 6/6/0/4, sub-area | 84.4 (1.046 ± 0.005) | 49.2 (1.150 ± 0.023) | 240.9 (1.019 ± 0.007) | 107.2 (1.045 ± 0.026) | 597.0 (1.031 ± 0.007) | 314.5 (1.116 ± 0.036) |
| bending-angle only 6/6/0/4, whole sensor | 119.8 (1.484 ± 0.010) | 91.4 (2.138 ± 0.052) | 278.2 (1.177 ± 0.011) | 156.8 (1.529 ± 0.058) | 764.0 (1.319 ± 0.014) | 427.3 (1.516 ± 0.066) |
| bending-angle only, float (F/F/0/F) | 80.8 (1.002 ± 0.002) | 43.3 (1.013 ± 0.010) | 238.3 (1.008 ± 0.005) | 104.4 (1.018 ± 0.022) | 582.6 (1.006 ± 0.006) | 298.3 (1.058 ± 0.032) |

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

![scan_y_AAAA](results/fig/scan_y_AAAA.png)

![scan_cells_y_AAAA](results/fig/scan_cells_y_AAAA.png)

![scan_x_AAAA](results/fig/scan_x_AAAA.png)

![scan_cells_x_AAAA](results/fig/scan_cells_x_AAAA.png)

![scan_alpha_AAAA](results/fig/scan_alpha_AAAA.png)

![scan_cells_alpha_AAAA](results/fig/scan_cells_alpha_AAAA.png)

![scan_beta_AAAA](results/fig/scan_beta_AAAA.png)

![scan_cells_beta_AAAA](results/fig/scan_cells_beta_AAAA.png)

#### AAAA: bits needed to stay within +10 % of the float reference (today's position base, measured)

Reference: "network, float" for the down-scans (others float); "bending-angle only, float" for the bending-angle-only family; for the up-scans from 4/4/4/4 (others at 4 bits) the same output unquantized with the other three at 4 bits where the scan has that end point (the rerun with the pT-ranked cap), otherwise the finest scanned value (the first scan). Rule: 68 % width only; in each replica the ratio curve is replaced by its running maximum from the finest value; the smallest passing bit count; quoted = 90 % quantile over replicas (median in brackets). Position bits are sub-area bits (whole sensor = +2). The design number holds for all its cells at once. The six-cell design number includes the cell |η| 1.8-2.4, pT ≥ 5 GeV with 995 tracks (5 below the 1,000 rule: minor deviation); the four-cell one pools the two forward |η| ranges as the plan's pooling order says.

| output (quantity read) | prompt, all | design number, six prompt cells | design number, forward |η| ranges pooled (four cells) | |eta| 0-1.1, pT 2-5 GeV | |eta| 0-1.1, pT >= 5 GeV | |eta| 1.1-1.8, pT 2-5 GeV | |eta| 1.1-1.8, pT >= 5 GeV | |eta| 1.8-2.4, pT 2-5 GeV | |eta| 1.8-2.4, pT >= 5 GeV | b/c daughters, pT 2-5 GeV | b/c daughters, pT >= 5 GeV | displaced inside IL1, pT 2-5 GeV | displaced inside IL1, pT >= 5 GeV | |eta| 1.1-2.4, pT 2-5 GeV | |eta| 1.1-2.4, pT >= 5 GeV |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| y (d0) | 7 (median 7) | 9 (median 9) | 9 (median 8) | 8 (median 7) | 9 (median 8) | 7 (median 7) | 9 (median 8) | 7 (median 7) | 8 (median 7) | 8 (median 7) | 8 (median 8) | 7 (median 7) | not read: fewer than 1,000 tracks | 7 (median 7) | 8 (median 8) |
| up from 4/4/4/4: y (d0) | 7 (median 7) | 9 (median 8) | 9 (median 8) | 7 (median 7) | 9 (median 8) | 7 (median 7) | 8 (median 8) | 7 (median 7) | 8 (median 7) | 8 (median 7) | 8 (median 8) | 7 (median 7) | not read: fewer than 1,000 tracks | 7 (median 7) | 8 (median 8) |
| x (z0) | 6 (median 6) | 7 (median 7) | 7 (median 7) | 6 (median 6) | 7 (median 7) | 6 (median 5) | 7 (median 7) | 5 (median 5) | 6 (median 5) | 7 (median 6) | 7 (median 7) | 6 (median 6) | not read: fewer than 1,000 tracks | 5 (median 5) | 7 (median 6) |
| up from 4/4/4/4: x (z0) | 6 (median 6) | 7 (median 6) | 7 (median 6) | 6 (median 6) | 7 (median 6) | 5 (median 5) | 6 (median 6) | 5 (median 5) | 6 (median 5) | 7 (median 6) | 7 (median 6) | 6 (median 6) | not read: fewer than 1,000 tracks | 5 (median 5) | 6 (median 6) |
| alpha (z0) | not sent passes | not sent (median not sent) | not sent (median not sent) | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not read: fewer than 1,000 tracks | not sent passes | not sent passes |
| up from 4/4/4/4: alpha (z0) | not sent passes | not sent (median not sent) | not sent (median not sent) | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not read: fewer than 1,000 tracks | not sent passes | not sent passes |
| beta (d0) | not sent passes | not sent (median not sent) | not sent (median not sent) | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not read: fewer than 1,000 tracks | not sent passes | not sent passes |
| up from 4/4/4/4: beta (d0) | not sent passes | not sent (median not sent) | not sent (median not sent) | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not read: fewer than 1,000 tracks | not sent passes | not sent passes |
| bending-angle-only family, beta (d0) (d0) | more than 7 bits (ratio at 7 bits 1.216, upper 90 % bound 1.223) | more than 7 (median more than 7) | more than 7 (median more than 7) | more than 7 bits (ratio at 7 bits 1.285, upper 90 % bound 1.295) | more than 7 bits (ratio at 7 bits 1.685, upper 90 % bound 1.732) | more than 7 bits (ratio at 7 bits 1.178, upper 90 % bound 1.191) | more than 7 bits (ratio at 7 bits 1.653, upper 90 % bound 1.708) | more than 7 bits (ratio at 7 bits 1.117, upper 90 % bound 1.130) | more than 7 bits (ratio at 7 bits 1.410, upper 90 % bound 1.494) | more than 7 bits (ratio at 7 bits 1.313, upper 90 % bound 1.355) | more than 7 bits (ratio at 7 bits 1.603, upper 90 % bound 1.680) | more than 7 bits (ratio at 7 bits 1.195, upper 90 % bound 1.228) | not read: fewer than 1,000 tracks | more than 7 bits (ratio at 7 bits 1.144, upper 90 % bound 1.153) | more than 7 bits (ratio at 7 bits 1.553, upper 90 % bound 1.613) |
| bending-angle-only family, x = y (d0) (d0) | 7 (median 7) | more than 8 (median 8) | more than 8 (median 8) | 7 (median 7) | more than 8 bits (ratio at 8 bits 1.087, upper 90 % bound 1.112) | 7 (median 7) | more than 8 bits (ratio at 8 bits 1.069, upper 90 % bound 1.105) | 7 (median 7) | 8 (median 7) | 8 (median 7) | 8 (median 8) | 7 (median 7) | not read: fewer than 1,000 tracks | 7 (median 7) | 8 (median 8) |
| bending-angle-only family, x = y (z0) (z0) | 6 (median 6) | 8 (median 7) | 7 (median 7) | 6 (median 6) | 7 (median 7) | 6 (median 5) | 7 (median 7) | 5 (median 5) | 6 (median 6) | 7 (median 7) | 7 (median 7) | 6 (median 6) | not read: fewer than 1,000 tracks | 5 (median 5) | 7 (median 6) |

Non-monotonic steps (a finer value worse than the next coarser one by more than 2 paired sd; reported, not smoothed):

- alpha, prompt, |eta| 1.1-1.8, pT 2-5 GeV: 5 bits worse than 4 by 0.004 (2.2 sd)
- beta, prompt, |eta| 1.1-2.4, pT 2-5 GeV: 7 bits worse than 6 by 0.002 (2.4 sd)
- up from 4/4/4/4: beta, displaced inside IL1, pT 2-5 GeV: 4 bits worse than 3 by 0.013 (2.0 sd)
- up from 4/4/4/4: beta, prompt, |eta| 1.1-2.4, pT 2-5 GeV: 5 bits worse than 4 by 0.003 (2.6 sd)


![scan_y_AAAI](results/fig/scan_y_AAAI.png)

![scan_cells_y_AAAI](results/fig/scan_cells_y_AAAI.png)

![scan_x_AAAI](results/fig/scan_x_AAAI.png)

![scan_cells_x_AAAI](results/fig/scan_cells_x_AAAI.png)

![scan_alpha_AAAI](results/fig/scan_alpha_AAAI.png)

![scan_cells_alpha_AAAI](results/fig/scan_cells_alpha_AAAI.png)

![scan_beta_AAAI](results/fig/scan_beta_AAAI.png)

![scan_cells_beta_AAAI](results/fig/scan_cells_beta_AAAI.png)

#### AAAI: bits needed to stay within +10 % of the float reference (today's position base, measured)

Reference: "network, float" for the down-scans (others float); "bending-angle only, float" for the bending-angle-only family; for the up-scans from 4/4/4/4 (others at 4 bits) the same output unquantized with the other three at 4 bits where the scan has that end point (the rerun with the pT-ranked cap), otherwise the finest scanned value (the first scan). Rule: 68 % width only; in each replica the ratio curve is replaced by its running maximum from the finest value; the smallest passing bit count; quoted = 90 % quantile over replicas (median in brackets). Position bits are sub-area bits (whole sensor = +2). The design number holds for all its cells at once. The six-cell design number includes the cell |η| 1.8-2.4, pT ≥ 5 GeV with 995 tracks (5 below the 1,000 rule: minor deviation); the four-cell one pools the two forward |η| ranges as the plan's pooling order says.

| output (quantity read) | prompt, all | design number, six prompt cells | design number, forward |η| ranges pooled (four cells) | |eta| 0-1.1, pT 2-5 GeV | |eta| 0-1.1, pT >= 5 GeV | |eta| 1.1-1.8, pT 2-5 GeV | |eta| 1.1-1.8, pT >= 5 GeV | |eta| 1.8-2.4, pT 2-5 GeV | |eta| 1.8-2.4, pT >= 5 GeV | b/c daughters, pT 2-5 GeV | b/c daughters, pT >= 5 GeV | displaced inside IL1, pT 2-5 GeV | displaced inside IL1, pT >= 5 GeV | |eta| 1.1-2.4, pT 2-5 GeV | |eta| 1.1-2.4, pT >= 5 GeV |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| y (d0) | 7 (median 7) | 9 (median 8) | 9 (median 8) | 7 (median 7) | 9 (median 8) | 7 (median 7) | 9 (median 8) | 7 (median 7) | 8 (median 8) | 8 (median 7) | 8 (median 8) | 7 (median 7) | not read: fewer than 1,000 tracks | 7 (median 7) | 8 (median 8) |
| up from 4/4/4/4: y (d0) | 7 (median 7) | 9 (median 8) | 8 (median 8) | 7 (median 7) | 8 (median 8) | 7 (median 7) | 8 (median 8) | 7 (median 7) | 8 (median 8) | 9 (median 7) | 8 (median 8) | 7 (median 7) | not read: fewer than 1,000 tracks | 7 (median 7) | 8 (median 8) |
| x (z0) | 6 (median 6) | 7 (median 7) | 7 (median 7) | 6 (median 6) | 7 (median 7) | 6 (median 5) | 7 (median 7) | 5 (median 5) | 6 (median 5) | 7 (median 6) | 7 (median 7) | 6 (median 6) | not read: fewer than 1,000 tracks | 5 (median 5) | 7 (median 6) |
| up from 4/4/4/4: x (z0) | 6 (median 6) | 7 (median 7) | 7 (median 7) | 6 (median 6) | 7 (median 7) | 6 (median 5) | 6 (median 6) | 5 (median 5) | 6 (median 6) | 7 (median 6) | 7 (median 7) | 6 (median 6) | not read: fewer than 1,000 tracks | 5 (median 5) | 6 (median 6) |
| alpha (z0) | not sent passes | not sent (median not sent) | not sent (median not sent) | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not read: fewer than 1,000 tracks | not sent passes | not sent passes |
| up from 4/4/4/4: alpha (z0) | not sent passes | not sent (median not sent) | not sent (median not sent) | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not read: fewer than 1,000 tracks | not sent passes | not sent passes |
| beta (d0) | not sent passes | not sent (median not sent) | not sent (median not sent) | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not read: fewer than 1,000 tracks | not sent passes | not sent passes |
| up from 4/4/4/4: beta (d0) | not sent passes | not sent (median not sent) | not sent (median not sent) | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not read: fewer than 1,000 tracks | not sent passes | not sent passes |
| bending-angle-only family, beta (d0) (d0) | more than 7 bits (ratio at 7 bits 1.224, upper 90 % bound 1.230) | more than 7 (median more than 7) | more than 7 (median more than 7) | more than 7 bits (ratio at 7 bits 1.291, upper 90 % bound 1.302) | more than 7 bits (ratio at 7 bits 1.739, upper 90 % bound 1.787) | more than 7 bits (ratio at 7 bits 1.176, upper 90 % bound 1.190) | more than 7 bits (ratio at 7 bits 1.643, upper 90 % bound 1.709) | more than 7 bits (ratio at 7 bits 1.119, upper 90 % bound 1.129) | more than 7 bits (ratio at 7 bits 1.462, upper 90 % bound 1.558) | more than 7 bits (ratio at 7 bits 1.269, upper 90 % bound 1.324) | more than 7 bits (ratio at 7 bits 1.600, upper 90 % bound 1.681) | more than 7 bits (ratio at 7 bits 1.194, upper 90 % bound 1.232) | not read: fewer than 1,000 tracks | more than 7 bits (ratio at 7 bits 1.145, upper 90 % bound 1.155) | more than 7 bits (ratio at 7 bits 1.575, upper 90 % bound 1.639) |
| bending-angle-only family, x = y (d0) (d0) | 7 (median 7) | more than 8 (median 8) | more than 8 (median 8) | 7 (median 7) | more than 8 bits (ratio at 8 bits 1.090, upper 90 % bound 1.110) | 7 (median 7) | more than 8 bits (ratio at 8 bits 1.067, upper 90 % bound 1.100) | 7 (median 7) | 8 (median 8) | 8 (median 7) | 8 (median 8) | 7 (median 7) | not read: fewer than 1,000 tracks | 7 (median 7) | 8 (median 8) |
| bending-angle-only family, x = y (z0) (z0) | 6 (median 6) | 8 (median 7) | 7 (median 7) | 6 (median 6) | 7 (median 7) | 6 (median 5) | 8 (median 7) | 5 (median 5) | 6 (median 6) | 7 (median 6) | 7 (median 7) | 6 (median 6) | not read: fewer than 1,000 tracks | 5 (median 5) | 7 (median 6) |

Non-monotonic steps (a finer value worse than the next coarser one by more than 2 paired sd; reported, not smoothed):

- none


![scan_y_IAAA](results/fig/scan_y_IAAA.png)

![scan_cells_y_IAAA](results/fig/scan_cells_y_IAAA.png)

![scan_x_IAAA](results/fig/scan_x_IAAA.png)

![scan_cells_x_IAAA](results/fig/scan_cells_x_IAAA.png)

![scan_alpha_IAAA](results/fig/scan_alpha_IAAA.png)

![scan_cells_alpha_IAAA](results/fig/scan_cells_alpha_IAAA.png)

![scan_beta_IAAA](results/fig/scan_beta_IAAA.png)

![scan_cells_beta_IAAA](results/fig/scan_cells_beta_IAAA.png)

#### IAAA: bits needed to stay within +10 % of the float reference (today's position base, measured)

Reference: "network, float" for the down-scans (others float); "bending-angle only, float" for the bending-angle-only family; for the up-scans from 4/4/4/4 (others at 4 bits) the same output unquantized with the other three at 4 bits where the scan has that end point (the rerun with the pT-ranked cap), otherwise the finest scanned value (the first scan). Rule: 68 % width only; in each replica the ratio curve is replaced by its running maximum from the finest value; the smallest passing bit count; quoted = 90 % quantile over replicas (median in brackets). Position bits are sub-area bits (whole sensor = +2). The design number holds for all its cells at once. The six-cell design number includes the cell |η| 1.8-2.4, pT ≥ 5 GeV with 995 tracks (5 below the 1,000 rule: minor deviation); the four-cell one pools the two forward |η| ranges as the plan's pooling order says.

| output (quantity read) | prompt, all | design number, six prompt cells | design number, forward |η| ranges pooled (four cells) | |eta| 0-1.1, pT 2-5 GeV | |eta| 0-1.1, pT >= 5 GeV | |eta| 1.1-1.8, pT 2-5 GeV | |eta| 1.1-1.8, pT >= 5 GeV | |eta| 1.8-2.4, pT 2-5 GeV | |eta| 1.8-2.4, pT >= 5 GeV | b/c daughters, pT 2-5 GeV | b/c daughters, pT >= 5 GeV | displaced inside IL1, pT 2-5 GeV | displaced inside IL1, pT >= 5 GeV | |eta| 1.1-2.4, pT 2-5 GeV | |eta| 1.1-2.4, pT >= 5 GeV |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| y (d0) | 6 (median 6) | 8 (median 8) | 8 (median 8) | 7 (median 7) | 8 (median 8) | 6 (median 6) | 8 (median 8) | 6 (median 6) | 8 (median 8) | 6 (median 6) | 8 (median 8) | 7 (median 6) | not read: fewer than 1,000 tracks | 6 (median 6) | 8 (median 8) |
| up from 4/4/4/4: y (d0) | 6 (median 6) | 8 (median 8) | 8 (median 8) | 7 (median 7) | 8 (median 8) | 6 (median 6) | 8 (median 8) | 6 (median 6) | 8 (median 7) | 7 (median 6) | 8 (median 8) | 7 (median 6) | not read: fewer than 1,000 tracks | 6 (median 6) | 8 (median 7) |
| x (z0) | 5 (median 5) | 7 (median 7) | 7 (median 7) | 6 (median 6) | 7 (median 7) | 5 (median 5) | 6 (median 6) | 6 (median 6) | 6 (median 6) | 6 (median 6) | 7 (median 6) | 6 (median 6) | not read: fewer than 1,000 tracks | 5 (median 5) | 6 (median 6) |
| up from 4/4/4/4: x (z0) | 5 (median 5) | 7 (median 7) | 7 (median 7) | 6 (median 6) | 7 (median 7) | 5 (median 5) | 6 (median 6) | 6 (median 6) | 7 (median 6) | 6 (median 6) | 7 (median 7) | 6 (median 6) | not read: fewer than 1,000 tracks | 5 (median 5) | 6 (median 6) |
| alpha (z0) | not sent passes | not sent (median not sent) | not sent (median not sent) | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not read: fewer than 1,000 tracks | not sent passes | not sent passes |
| up from 4/4/4/4: alpha (z0) | not sent passes | not sent (median not sent) | not sent (median not sent) | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not read: fewer than 1,000 tracks | not sent passes | not sent passes |
| beta (d0) | not sent passes | not sent (median not sent) | not sent (median not sent) | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not read: fewer than 1,000 tracks | not sent passes | not sent passes |
| up from 4/4/4/4: beta (d0) | not sent passes | not sent (median not sent) | not sent (median not sent) | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not read: fewer than 1,000 tracks | not sent passes | not sent passes |
| bending-angle-only family, beta (d0) (d0) | 4 (median 2) | more than 7 (median more than 7) | more than 7 (median more than 7) | more than 7 bits (ratio at 7 bits 1.134, upper 90 % bound 1.141) | more than 7 bits (ratio at 7 bits 1.399, upper 90 % bound 1.443) | 2 or fewer | more than 7 bits (ratio at 7 bits 1.250, upper 90 % bound 1.298) | 2 or fewer | more than 7 bits (ratio at 7 bits 1.157, upper 90 % bound 1.224) | 2 or fewer | more than 7 bits (ratio at 7 bits 1.356, upper 90 % bound 1.404) | more than 7 bits (ratio at 7 bits 1.085, upper 90 % bound 1.111) | not read: fewer than 1,000 tracks | 2 or fewer | more than 7 bits (ratio at 7 bits 1.211, upper 90 % bound 1.254) |
| bending-angle-only family, x = y (d0) (d0) | 6 (median 6) | 8 (median 8) | 8 (median 8) | 7 (median 7) | 8 (median 8) | 6 (median 6) | 8 (median 8) | 6 (median 6) | 8 (median 7) | 6 (median 6) | 8 (median 8) | 7 (median 6) | not read: fewer than 1,000 tracks | 6 (median 6) | 8 (median 8) |
| bending-angle-only family, x = y (z0) (z0) | 5 (median 5) | 7 (median 7) | 7 (median 7) | 6 (median 6) | 7 (median 7) | 5 (median 5) | 6 (median 6) | 6 (median 6) | 7 (median 6) | 7 (median 6) | 7 (median 6) | 6 (median 6) | not read: fewer than 1,000 tracks | 6 (median 5) | 6 (median 6) |

Non-monotonic steps (a finer value worse than the next coarser one by more than 2 paired sd; reported, not smoothed):

- up from 4/4/4/4: beta, prompt, |eta| 1.1-1.8, pT >= 5 GeV: 4 bits worse than 3 by 0.016 (2.1 sd)
- up from 4/4/4/4: beta, b/c daughters, pT 2-5 GeV: 6 bits worse than 5 by 0.003 (2.1 sd)
- up from 4/4/4/4: beta, displaced inside IL1, pT 2-5 GeV: 5 bits worse than 4 by 0.012 (2.2 sd)
- up from 4/4/4/4: beta, prompt, |eta| 1.1-2.4, pT >= 5 GeV: 4 bits worse than 3 by 0.017 (2.1 sd)


## 4. Allocations with 16 bits, and the bending-angle-only family

#### AAAA: allocations with 16 bits in total (sub-area), per-link angle ranges, and their one-global-range twins

| quantization scenario | d0 [µm] | z0 [µm] | d0 ÷ unquantized, no cluster limit | z0 ÷ unquantized, no cluster limit | d0 ÷ network, float | z0 ÷ network, float | share of replicas best among the listed per-link allocations, d0 / z0 |
|---|---|---|---|---|---|---|---|
| 4/4/4/4, sub-area | 77.0 ± 0.3 | 117.1 ± 0.7 | 2.224 [2.211, 2.235] | 1.425 [1.415, 1.435] | 2.162 [2.150, 2.172] | 1.393 [1.384, 1.404] | 0.00 / 0.00 |
| 5/5/3/3 (x 75 µm, y 75 µm) | 54.9 ± 0.2 | 94.6 ± 0.7 | 1.586 [1.578, 1.594] | 1.151 [1.144, 1.157] | 1.542 [1.534, 1.549] | 1.125 [1.119, 1.133] | 0.00 / 0.00 |
| 6/6/2/2 (x 37.5 µm, y 37.5 µm) | 43.4 ± 0.2 | 87.3 ± 0.6 | 1.253 [1.247, 1.258] | 1.062 [1.057, 1.068] | 1.218 [1.213, 1.223] | 1.038 [1.034, 1.045] | 0.00 / 0.00 |
| 5/6/2/3 (x 75 µm, y 37.5 µm) | 43.1 ± 0.2 | 94.4 ± 0.6 | 1.247 [1.241, 1.252] | 1.148 [1.142, 1.154] | 1.212 [1.207, 1.217] | 1.122 [1.117, 1.129] | 0.00 / 0.00 |
| 4/6/3/3 (x 150 µm, y 37.5 µm) | 43.0 ± 0.2 | 116.7 ± 0.6 | 1.242 [1.236, 1.248] | 1.419 [1.411, 1.429] | 1.208 [1.202, 1.213] | 1.388 [1.379, 1.399] | 0.00 / 0.00 |
| 4/7/2/3 (x 150 µm, y 18.75 µm) | 37.3 ± 0.2 | 116.1 ± 0.6 | 1.078 [1.074, 1.082] | 1.413 [1.404, 1.423] | 1.048 [1.044, 1.051] | 1.381 [1.373, 1.393] | 0.00 / 0.00 |
| 5/7/2/2 (x 75 µm, y 18.75 µm) | 37.6 ± 0.2 | 94.8 ± 0.6 | 1.086 [1.082, 1.090] | 1.153 [1.147, 1.159] | 1.056 [1.052, 1.059] | 1.128 [1.122, 1.135] | 0.00 / 0.00 |
| 6/7/0/3 (x 37.5 µm, y 18.75 µm) | 37.7 ± 0.2 | 87.4 ± 0.6 | 1.089 [1.085, 1.093] | 1.064 [1.058, 1.068] | 1.059 [1.055, 1.062] | 1.040 [1.036, 1.045] | 0.00 / 0.00 |
| bending-angle only 6/6/0/4, sub-area | 43.4 ± 0.2 | 87.1 ± 0.7 | 1.253 [1.248, 1.258] | 1.059 [1.054, 1.065] | 1.218 [1.213, 1.223] | 1.036 [1.031, 1.042] | 0.00 / 0.00 |
| 7/7/0/2 (x 18.75 µm, y 18.75 µm) | 37.9 ± 0.2 | 85.7 ± 0.7 | 1.095 [1.090, 1.099] | 1.042 [1.038, 1.047] | 1.064 [1.060, 1.068] | 1.019 [1.016, 1.024] | 0.00 / 0.04 |
| 8/8/0/0 (x 9.375 µm, y 9.375 µm) | 36.6 ± 0.2 | 85.2 ± 0.7 | 1.057 [1.053, 1.060] | 1.036 [1.032, 1.040] | 1.027 [1.024, 1.030] | 1.013 [1.010, 1.017] | 1.00 / 0.96 |
| 4/4/4/4 (x 150 µm, y 150 µm), one global angle range | 77.1 ± 0.3 | 116.9 ± 0.7 | 2.228 [2.215, 2.239] | 1.422 [1.413, 1.432] | 2.165 [2.154, 2.176] | 1.390 [1.382, 1.402] | – |
| 5/5/3/3 (x 75 µm, y 75 µm), one global angle range | 55.0 ± 0.2 | 94.8 ± 0.6 | 1.588 [1.580, 1.596] | 1.153 [1.146, 1.159] | 1.544 [1.537, 1.551] | 1.127 [1.121, 1.134] | – |
| 6/6/2/2 (x 37.5 µm, y 37.5 µm), one global angle range | 43.4 ± 0.2 | 87.5 ± 0.7 | 1.255 [1.250, 1.260] | 1.064 [1.059, 1.070] | 1.220 [1.215, 1.225] | 1.040 [1.036, 1.047] | – |
| 5/6/2/3 (x 75 µm, y 37.5 µm), one global angle range | 43.3 ± 0.2 | 94.8 ± 0.6 | 1.251 [1.245, 1.256] | 1.152 [1.146, 1.159] | 1.216 [1.211, 1.221] | 1.127 [1.121, 1.135] | – |
| 4/6/3/3 (x 150 µm, y 37.5 µm), one global angle range | 43.1 ± 0.2 | 116.6 ± 0.6 | 1.244 [1.238, 1.250] | 1.418 [1.409, 1.428] | 1.210 [1.204, 1.215] | 1.387 [1.378, 1.398] | – |
| 4/7/2/3 (x 150 µm, y 18.75 µm), one global angle range | 37.4 ± 0.2 | 116.6 ± 0.6 | 1.080 [1.076, 1.084] | 1.418 [1.409, 1.427] | 1.050 [1.046, 1.054] | 1.386 [1.378, 1.398] | – |
| 5/7/2/2 (x 75 µm, y 18.75 µm), one global angle range | 37.7 ± 0.2 | 95.1 ± 0.7 | 1.088 [1.084, 1.092] | 1.156 [1.150, 1.163] | 1.057 [1.054, 1.061] | 1.131 [1.125, 1.139] | – |
| 6/7/0/3 (x 37.5 µm, y 18.75 µm), one global angle range | 37.8 ± 0.2 | 87.6 ± 0.6 | 1.091 [1.087, 1.095] | 1.065 [1.060, 1.070] | 1.060 [1.057, 1.064] | 1.041 [1.037, 1.047] | – |
| 6/6/0/4 (x 37.5 µm, y 37.5 µm), one global angle range | 43.3 ± 0.2 | 87.1 ± 0.6 | 1.251 [1.246, 1.257] | 1.059 [1.054, 1.065] | 1.216 [1.212, 1.222] | 1.035 [1.032, 1.042] | – |
| 7/7/0/2 (x 18.75 µm, y 18.75 µm), one global angle range | 37.9 ± 0.2 | 85.6 ± 0.7 | 1.096 [1.091, 1.100] | 1.041 [1.037, 1.046] | 1.065 [1.061, 1.069] | 1.018 [1.015, 1.023] | – |

#### AAAA: bending-angle-only family (comparison only: whether a one-angle refit is implementable is doubtful)

| quantization scenario | d0 [µm] | z0 [µm] | d0 ÷ unquantized, no cluster limit | z0 ÷ unquantized, no cluster limit | d0 ÷ bending-angle only, float (F/F/0/F) | z0 ÷ bending-angle only, float (F/F/0/F) |
|---|---|---|---|---|---|---|
| bending-angle only, float (F/F/0/F) | 35.6 ± 0.2 | 84.4 ± 0.8 | 1.029 [1.027, 1.032] | 1.027 [1.023, 1.031] | 1.000 [1.000, 1.000] | 1.000 [1.000, 1.000] |
| x 37.5um / y 37.5um / alpha 0 / beta 2b | 43.5 ± 0.2 | 87.4 ± 0.7 | 1.255 [1.249, 1.260] | 1.063 [1.059, 1.070] | 1.220 [1.214, 1.224] | 1.036 [1.031, 1.041] |
| x 37.5um / y 37.5um / alpha 0 / beta 3b | 43.3 ± 0.2 | 87.1 ± 0.6 | 1.251 [1.245, 1.256] | 1.059 [1.054, 1.065] | 1.215 [1.210, 1.220] | 1.031 [1.027, 1.037] |
| bending-angle only 6/6/0/4, sub-area | 43.4 ± 0.2 | 87.1 ± 0.7 | 1.253 [1.248, 1.258] | 1.059 [1.054, 1.065] | 1.217 [1.213, 1.222] | 1.031 [1.026, 1.037] |
| x 37.5um / y 37.5um / alpha 0 / beta 5b | 43.3 ± 0.2 | 87.1 ± 0.7 | 1.252 [1.247, 1.257] | 1.060 [1.055, 1.065] | 1.216 [1.212, 1.222] | 1.032 [1.027, 1.038] |
| x 37.5um / y 37.5um / alpha 0 / beta 6b | 43.3 ± 0.2 | 87.1 ± 0.7 | 1.252 [1.246, 1.257] | 1.060 [1.055, 1.065] | 1.216 [1.212, 1.221] | 1.032 [1.027, 1.038] |
| x 37.5um / y 37.5um / alpha 0 / beta 7b | 43.3 ± 0.2 | 87.1 ± 0.7 | 1.252 [1.246, 1.257] | 1.060 [1.054, 1.065] | 1.216 [1.211, 1.221] | 1.032 [1.026, 1.038] |
| x 150um / y 150um / alpha 0 / beta 4b | 77.5 ± 0.3 | 118.1 ± 0.7 | 2.240 [2.228, 2.253] | 1.437 [1.427, 1.447] | 2.176 [2.165, 2.187] | 1.399 [1.389, 1.410] |
| x 75um / y 75um / alpha 0 / beta 4b | 55.0 ± 0.2 | 94.9 ± 0.7 | 1.589 [1.580, 1.596] | 1.155 [1.148, 1.161] | 1.543 [1.536, 1.550] | 1.124 [1.117, 1.132] |
| x 18.75um / y 18.75um / alpha 0 / beta 4b | 37.8 ± 0.2 | 84.9 ± 0.7 | 1.091 [1.086, 1.095] | 1.033 [1.028, 1.037] | 1.060 [1.056, 1.063] | 1.006 [1.002, 1.009] |
| x 9.375um / y 9.375um / alpha 0 / beta 4b | 36.3 ± 0.2 | 84.6 ± 0.7 | 1.049 [1.045, 1.052] | 1.029 [1.025, 1.033] | 1.019 [1.016, 1.021] | 1.002 [0.999, 1.005] |
| x 37.5um / y 37.5um / alpha 0 / beta 2b, one global angle range | 43.5 ± 0.2 | 87.6 ± 0.7 | 1.256 [1.250, 1.261] | 1.066 [1.060, 1.071] | 1.220 [1.215, 1.225] | 1.038 [1.032, 1.043] |
| x 37.5um / y 37.5um / alpha 0 / beta 3b, one global angle range | 43.4 ± 0.2 | 87.2 ± 0.7 | 1.255 [1.249, 1.260] | 1.061 [1.056, 1.067] | 1.219 [1.214, 1.224] | 1.033 [1.028, 1.039] |
| 6/6/0/4 (x 37.5 µm, y 37.5 µm), one global angle range | 43.3 ± 0.2 | 87.1 ± 0.6 | 1.251 [1.246, 1.257] | 1.059 [1.054, 1.065] | 1.216 [1.211, 1.221] | 1.031 [1.026, 1.037] |
| x 37.5um / y 37.5um / alpha 0 / beta 5b, one global angle range | 43.4 ± 0.2 | 87.1 ± 0.6 | 1.253 [1.247, 1.258] | 1.059 [1.054, 1.064] | 1.217 [1.212, 1.222] | 1.031 [1.026, 1.037] |
| x 37.5um / y 37.5um / alpha 0 / beta 6b, one global angle range | 43.3 ± 0.2 | 87.2 ± 0.7 | 1.252 [1.246, 1.257] | 1.061 [1.055, 1.066] | 1.216 [1.212, 1.221] | 1.033 [1.028, 1.039] |
| x 37.5um / y 37.5um / alpha 0 / beta 7b, one global angle range | 43.3 ± 0.2 | 87.1 ± 0.7 | 1.252 [1.246, 1.257] | 1.060 [1.055, 1.066] | 1.216 [1.212, 1.221] | 1.032 [1.027, 1.038] |
| bending-angle only 6/6/0/4, whole sensor | 77.5 ± 0.3 | 118.1 ± 0.7 | 2.240 [2.228, 2.253] | 1.437 [1.427, 1.447] | 2.176 [2.165, 2.187] | 1.399 [1.389, 1.410] |

![bending family](results/fig/bending_family_{s}.png)

#### AAAI: allocations with 16 bits in total (sub-area), per-link angle ranges, and their one-global-range twins

| quantization scenario | d0 [µm] | z0 [µm] | d0 ÷ unquantized, no cluster limit | z0 ÷ unquantized, no cluster limit | d0 ÷ network, float | z0 ÷ network, float | share of replicas best among the listed per-link allocations, d0 / z0 |
|---|---|---|---|---|---|---|---|
| 4/4/4/4, sub-area | 78.6 ± 0.3 | 121.1 ± 0.8 | 2.270 [2.258, 2.282] | 1.469 [1.459, 1.480] | 2.203 [2.192, 2.214] | 1.430 [1.422, 1.442] | 0.00 / 0.00 |
| 5/5/3/3 (x 75 µm, y 75 µm) | 55.4 ± 0.3 | 96.2 ± 0.7 | 1.600 [1.593, 1.609] | 1.167 [1.160, 1.174] | 1.553 [1.546, 1.561] | 1.136 [1.130, 1.144] | 0.00 / 0.00 |
| 6/6/2/2 (x 37.5 µm, y 37.5 µm) | 43.7 ± 0.2 | 88.5 ± 0.7 | 1.262 [1.257, 1.268] | 1.074 [1.069, 1.079] | 1.225 [1.220, 1.230] | 1.046 [1.042, 1.052] | 0.00 / 0.00 |
| 5/6/2/3 (x 75 µm, y 37.5 µm) | 43.6 ± 0.2 | 96.3 ± 0.6 | 1.258 [1.252, 1.264] | 1.168 [1.162, 1.175] | 1.221 [1.216, 1.226] | 1.137 [1.132, 1.145] | 0.00 / 0.00 |
| 4/6/3/3 (x 150 µm, y 37.5 µm) | 43.4 ± 0.2 | 119.9 ± 0.6 | 1.252 [1.247, 1.258] | 1.455 [1.445, 1.465] | 1.215 [1.210, 1.220] | 1.417 [1.408, 1.428] | 0.00 / 0.00 |
| 4/7/2/3 (x 150 µm, y 18.75 µm) | 37.7 ± 0.2 | 120.3 ± 0.6 | 1.087 [1.083, 1.091] | 1.459 [1.449, 1.468] | 1.055 [1.051, 1.058] | 1.421 [1.411, 1.432] | 0.00 / 0.00 |
| 5/7/2/2 (x 75 µm, y 18.75 µm) | 37.8 ± 0.2 | 96.4 ± 0.7 | 1.093 [1.089, 1.097] | 1.170 [1.164, 1.177] | 1.061 [1.057, 1.064] | 1.139 [1.134, 1.147] | 0.00 / 0.00 |
| 6/7/0/3 (x 37.5 µm, y 18.75 µm) | 38.0 ± 0.2 | 88.6 ± 0.6 | 1.097 [1.093, 1.101] | 1.075 [1.069, 1.079] | 1.065 [1.061, 1.068] | 1.046 [1.043, 1.051] | 0.00 / 0.00 |
| bending-angle only 6/6/0/4, sub-area | 43.9 ± 0.2 | 88.5 ± 0.7 | 1.266 [1.260, 1.272] | 1.074 [1.068, 1.079] | 1.229 [1.223, 1.234] | 1.045 [1.041, 1.051] | 0.00 / 0.00 |
| 7/7/0/2 (x 18.75 µm, y 18.75 µm) | 38.1 ± 0.2 | 86.3 ± 0.7 | 1.100 [1.096, 1.104] | 1.048 [1.043, 1.052] | 1.067 [1.064, 1.071] | 1.020 [1.017, 1.025] | 0.00 / 0.64 |
| 8/8/0/0 (x 9.375 µm, y 9.375 µm) | 36.7 ± 0.2 | 86.5 ± 0.7 | 1.059 [1.056, 1.063] | 1.050 [1.045, 1.054] | 1.028 [1.026, 1.032] | 1.022 [1.019, 1.026] | 1.00 / 0.36 |
| 4/4/4/4 (x 150 µm, y 150 µm), one global angle range | 78.9 ± 0.3 | 121.3 ± 0.7 | 2.277 [2.264, 2.288] | 1.472 [1.462, 1.482] | 2.210 [2.198, 2.219] | 1.433 [1.424, 1.444] | – |
| 5/5/3/3 (x 75 µm, y 75 µm), one global angle range | 55.7 ± 0.3 | 96.5 ± 0.6 | 1.608 [1.600, 1.616] | 1.171 [1.164, 1.178] | 1.561 [1.553, 1.568] | 1.140 [1.134, 1.148] | – |
| 6/6/2/2 (x 37.5 µm, y 37.5 µm), one global angle range | 43.9 ± 0.2 | 88.9 ± 0.7 | 1.269 [1.263, 1.275] | 1.078 [1.073, 1.084] | 1.231 [1.226, 1.236] | 1.050 [1.046, 1.056] | – |
| 5/6/2/3 (x 75 µm, y 37.5 µm), one global angle range | 43.7 ± 0.2 | 96.7 ± 0.6 | 1.261 [1.255, 1.267] | 1.173 [1.167, 1.180] | 1.224 [1.218, 1.229] | 1.143 [1.137, 1.150] | – |
| 4/6/3/3 (x 150 µm, y 37.5 µm), one global angle range | 43.5 ± 0.2 | 120.2 ± 0.6 | 1.255 [1.250, 1.261] | 1.459 [1.449, 1.469] | 1.218 [1.213, 1.223] | 1.421 [1.411, 1.431] | – |
| 4/7/2/3 (x 150 µm, y 18.75 µm), one global angle range | 37.7 ± 0.2 | 120.4 ± 0.6 | 1.089 [1.085, 1.093] | 1.461 [1.450, 1.470] | 1.057 [1.053, 1.060] | 1.422 [1.413, 1.433] | – |
| 5/7/2/2 (x 75 µm, y 18.75 µm), one global angle range | 38.0 ± 0.2 | 96.9 ± 0.7 | 1.096 [1.092, 1.100] | 1.176 [1.169, 1.182] | 1.064 [1.060, 1.067] | 1.145 [1.140, 1.152] | – |
| 6/7/0/3 (x 37.5 µm, y 18.75 µm), one global angle range | 38.0 ± 0.2 | 88.7 ± 0.6 | 1.097 [1.093, 1.101] | 1.077 [1.071, 1.082] | 1.065 [1.061, 1.068] | 1.048 [1.044, 1.054] | – |
| 6/6/0/4 (x 37.5 µm, y 37.5 µm), one global angle range | 43.8 ± 0.2 | 88.6 ± 0.7 | 1.265 [1.259, 1.271] | 1.075 [1.069, 1.081] | 1.228 [1.222, 1.233] | 1.047 [1.043, 1.052] | – |
| 7/7/0/2 (x 18.75 µm, y 18.75 µm), one global angle range | 38.1 ± 0.2 | 86.6 ± 0.7 | 1.101 [1.097, 1.105] | 1.051 [1.047, 1.056] | 1.069 [1.065, 1.072] | 1.024 [1.020, 1.028] | – |

#### AAAI: bending-angle-only family (comparison only: whether a one-angle refit is implementable is doubtful)

| quantization scenario | d0 [µm] | z0 [µm] | d0 ÷ unquantized, no cluster limit | z0 ÷ unquantized, no cluster limit | d0 ÷ bending-angle only, float (F/F/0/F) | z0 ÷ bending-angle only, float (F/F/0/F) |
|---|---|---|---|---|---|---|
| bending-angle only, float (F/F/0/F) | 35.8 ± 0.2 | 85.3 ± 0.7 | 1.034 [1.032, 1.037] | 1.035 [1.031, 1.039] | 1.000 [1.000, 1.000] | 1.000 [1.000, 1.000] |
| x 37.5um / y 37.5um / alpha 0 / beta 2b | 43.9 ± 0.2 | 89.1 ± 0.7 | 1.268 [1.262, 1.274] | 1.081 [1.076, 1.087] | 1.226 [1.220, 1.231] | 1.044 [1.039, 1.050] |
| x 37.5um / y 37.5um / alpha 0 / beta 3b | 43.8 ± 0.2 | 88.7 ± 0.7 | 1.264 [1.259, 1.271] | 1.077 [1.071, 1.082] | 1.223 [1.217, 1.228] | 1.040 [1.035, 1.045] |
| bending-angle only 6/6/0/4, sub-area | 43.9 ± 0.2 | 88.5 ± 0.7 | 1.266 [1.260, 1.272] | 1.074 [1.068, 1.079] | 1.224 [1.218, 1.229] | 1.037 [1.032, 1.042] |
| x 37.5um / y 37.5um / alpha 0 / beta 5b | 43.8 ± 0.2 | 88.7 ± 0.7 | 1.265 [1.260, 1.272] | 1.076 [1.070, 1.081] | 1.224 [1.218, 1.228] | 1.039 [1.034, 1.044] |
| x 37.5um / y 37.5um / alpha 0 / beta 6b | 43.8 ± 0.2 | 88.6 ± 0.7 | 1.265 [1.260, 1.272] | 1.075 [1.070, 1.080] | 1.223 [1.218, 1.228] | 1.038 [1.034, 1.043] |
| x 37.5um / y 37.5um / alpha 0 / beta 7b | 43.8 ± 0.2 | 88.5 ± 0.7 | 1.265 [1.260, 1.272] | 1.074 [1.069, 1.080] | 1.224 [1.218, 1.228] | 1.038 [1.033, 1.043] |
| x 150um / y 150um / alpha 0 / beta 4b | 79.2 ± 0.3 | 122.3 ± 0.7 | 2.287 [2.275, 2.299] | 1.484 [1.474, 1.494] | 2.212 [2.199, 2.221] | 1.434 [1.424, 1.444] |
| x 75um / y 75um / alpha 0 / beta 4b | 55.7 ± 0.3 | 96.8 ± 0.6 | 1.609 [1.602, 1.618] | 1.175 [1.168, 1.182] | 1.556 [1.548, 1.563] | 1.135 [1.128, 1.141] |
| x 18.75um / y 18.75um / alpha 0 / beta 4b | 38.0 ± 0.2 | 85.8 ± 0.7 | 1.096 [1.092, 1.100] | 1.041 [1.036, 1.045] | 1.060 [1.056, 1.063] | 1.006 [1.002, 1.009] |
| x 9.375um / y 9.375um / alpha 0 / beta 4b | 36.4 ± 0.2 | 85.5 ± 0.7 | 1.052 [1.048, 1.055] | 1.037 [1.032, 1.041] | 1.017 [1.014, 1.019] | 1.002 [0.999, 1.004] |
| x 37.5um / y 37.5um / alpha 0 / beta 2b, one global angle range | 44.0 ± 0.2 | 89.3 ± 0.7 | 1.271 [1.265, 1.277] | 1.083 [1.077, 1.089] | 1.229 [1.223, 1.234] | 1.046 [1.041, 1.052] |
| x 37.5um / y 37.5um / alpha 0 / beta 3b, one global angle range | 43.9 ± 0.2 | 88.7 ± 0.7 | 1.268 [1.263, 1.274] | 1.077 [1.072, 1.083] | 1.227 [1.220, 1.231] | 1.040 [1.036, 1.046] |
| 6/6/0/4 (x 37.5 µm, y 37.5 µm), one global angle range | 43.8 ± 0.2 | 88.6 ± 0.7 | 1.265 [1.259, 1.271] | 1.075 [1.069, 1.081] | 1.223 [1.217, 1.228] | 1.038 [1.034, 1.044] |
| x 37.5um / y 37.5um / alpha 0 / beta 5b, one global angle range | 43.8 ± 0.2 | 88.6 ± 0.7 | 1.265 [1.260, 1.272] | 1.075 [1.069, 1.080] | 1.224 [1.218, 1.229] | 1.038 [1.033, 1.043] |
| x 37.5um / y 37.5um / alpha 0 / beta 6b, one global angle range | 43.8 ± 0.2 | 88.6 ± 0.7 | 1.266 [1.260, 1.272] | 1.076 [1.070, 1.081] | 1.224 [1.219, 1.229] | 1.039 [1.034, 1.044] |
| x 37.5um / y 37.5um / alpha 0 / beta 7b, one global angle range | 43.9 ± 0.2 | 88.6 ± 0.7 | 1.266 [1.260, 1.272] | 1.075 [1.070, 1.081] | 1.224 [1.218, 1.229] | 1.039 [1.034, 1.044] |
| bending-angle only 6/6/0/4, whole sensor | 79.2 ± 0.3 | 122.3 ± 0.7 | 2.287 [2.275, 2.299] | 1.484 [1.474, 1.494] | 2.212 [2.199, 2.221] | 1.434 [1.424, 1.444] |

![bending family](results/fig/bending_family_{s}.png)

#### IAAA: allocations with 16 bits in total (sub-area), per-link angle ranges, and their one-global-range twins

| quantization scenario | d0 [µm] | z0 [µm] | d0 ÷ unquantized, no cluster limit | z0 ÷ unquantized, no cluster limit | d0 ÷ network, float | z0 ÷ network, float | share of replicas best among the listed per-link allocations, d0 / z0 |
|---|---|---|---|---|---|---|---|
| 4/4/4/4, sub-area | 128.8 ± 0.6 | 227.7 ± 1.5 | 1.589 [1.580, 1.597] | 1.244 [1.236, 1.251] | 1.576 [1.568, 1.585] | 1.243 [1.236, 1.251] | 0.00 / 0.00 |
| 5/5/3/3 (x 75 µm, y 75 µm) | 102.6 ± 0.5 | 197.2 ± 1.6 | 1.266 [1.260, 1.273] | 1.077 [1.071, 1.083] | 1.256 [1.250, 1.263] | 1.077 [1.071, 1.083] | 0.00 / 0.00 |
| 6/6/2/2 (x 37.5 µm, y 37.5 µm) | 89.7 ± 0.4 | 187.9 ± 1.6 | 1.107 [1.102, 1.112] | 1.026 [1.021, 1.031] | 1.098 [1.094, 1.103] | 1.026 [1.021, 1.031] | 0.00 / 0.00 |
| 5/6/2/3 (x 75 µm, y 37.5 µm) | 89.4 ± 0.4 | 198.7 ± 1.6 | 1.103 [1.098, 1.108] | 1.085 [1.079, 1.091] | 1.094 [1.090, 1.099] | 1.084 [1.079, 1.091] | 0.00 / 0.00 |
| 4/6/3/3 (x 150 µm, y 37.5 µm) | 89.3 ± 0.4 | 229.9 ± 1.8 | 1.101 [1.096, 1.106] | 1.255 [1.248, 1.264] | 1.093 [1.088, 1.097] | 1.255 [1.248, 1.264] | 0.00 / 0.00 |
| 4/7/2/3 (x 150 µm, y 18.75 µm) | 83.6 ± 0.4 | 231.2 ± 1.9 | 1.032 [1.028, 1.036] | 1.263 [1.255, 1.272] | 1.023 [1.020, 1.027] | 1.262 [1.255, 1.271] | 0.06 / 0.00 |
| 5/7/2/2 (x 75 µm, y 18.75 µm) | 84.0 ± 0.5 | 198.9 ± 1.6 | 1.036 [1.032, 1.040] | 1.086 [1.080, 1.092] | 1.028 [1.024, 1.032] | 1.085 [1.080, 1.092] | 0.00 / 0.00 |
| 6/7/0/3 (x 37.5 µm, y 18.75 µm) | 83.9 ± 0.4 | 188.5 ± 1.7 | 1.035 [1.031, 1.038] | 1.030 [1.025, 1.034] | 1.026 [1.022, 1.030] | 1.029 [1.025, 1.034] | 0.01 / 0.00 |
| bending-angle only 6/6/0/4, sub-area | 89.4 ± 0.4 | 187.4 ± 1.6 | 1.103 [1.098, 1.108] | 1.023 [1.019, 1.028] | 1.095 [1.090, 1.099] | 1.023 [1.019, 1.028] | 0.00 / 0.02 |
| 7/7/0/2 (x 18.75 µm, y 18.75 µm) | 84.2 ± 0.5 | 186.1 ± 1.6 | 1.039 [1.035, 1.043] | 1.016 [1.011, 1.019] | 1.031 [1.027, 1.035] | 1.016 [1.011, 1.019] | 0.00 / 0.80 |
| 8/8/0/0 (x 9.375 µm, y 9.375 µm) | 83.1 ± 0.5 | 186.5 ± 1.5 | 1.026 [1.022, 1.029] | 1.019 [1.016, 1.022] | 1.018 [1.015, 1.021] | 1.018 [1.015, 1.022] | 0.94 / 0.17 |
| 4/4/4/4 (x 150 µm, y 150 µm), one global angle range | 129.0 ± 0.6 | 227.8 ± 1.5 | 1.592 [1.583, 1.601] | 1.244 [1.237, 1.252] | 1.579 [1.571, 1.588] | 1.243 [1.237, 1.251] | – |
| 5/5/3/3 (x 75 µm, y 75 µm), one global angle range | 102.7 ± 0.5 | 197.5 ± 1.6 | 1.268 [1.262, 1.274] | 1.078 [1.073, 1.084] | 1.258 [1.252, 1.264] | 1.078 [1.073, 1.085] | – |
| 6/6/2/2 (x 37.5 µm, y 37.5 µm), one global angle range | 89.6 ± 0.4 | 188.9 ± 1.7 | 1.106 [1.101, 1.110] | 1.032 [1.026, 1.036] | 1.097 [1.092, 1.101] | 1.031 [1.026, 1.036] | – |
| 5/6/2/3 (x 75 µm, y 37.5 µm), one global angle range | 89.6 ± 0.4 | 198.1 ± 1.6 | 1.105 [1.101, 1.110] | 1.082 [1.076, 1.088] | 1.096 [1.092, 1.101] | 1.081 [1.076, 1.088] | – |
| 4/6/3/3 (x 150 µm, y 37.5 µm), one global angle range | 89.4 ± 0.4 | 229.5 ± 1.8 | 1.103 [1.098, 1.107] | 1.253 [1.247, 1.262] | 1.094 [1.089, 1.098] | 1.253 [1.246, 1.262] | – |
| 4/7/2/3 (x 150 µm, y 18.75 µm), one global angle range | 83.9 ± 0.4 | 231.2 ± 2.0 | 1.035 [1.031, 1.038] | 1.262 [1.254, 1.271] | 1.027 [1.022, 1.030] | 1.262 [1.254, 1.270] | – |
| 5/7/2/2 (x 75 µm, y 18.75 µm), one global angle range | 84.2 ± 0.5 | 199.9 ± 1.6 | 1.039 [1.035, 1.042] | 1.091 [1.086, 1.098] | 1.030 [1.027, 1.034] | 1.091 [1.086, 1.098] | – |
| 6/7/0/3 (x 37.5 µm, y 18.75 µm), one global angle range | 84.1 ± 0.5 | 188.5 ± 1.7 | 1.038 [1.034, 1.042] | 1.029 [1.024, 1.034] | 1.030 [1.026, 1.033] | 1.029 [1.024, 1.034] | – |
| 6/6/0/4 (x 37.5 µm, y 37.5 µm), one global angle range | 89.6 ± 0.4 | 187.1 ± 1.5 | 1.106 [1.101, 1.110] | 1.022 [1.017, 1.026] | 1.097 [1.092, 1.101] | 1.021 [1.017, 1.026] | – |
| 7/7/0/2 (x 18.75 µm, y 18.75 µm), one global angle range | 84.3 ± 0.5 | 186.1 ± 1.6 | 1.041 [1.037, 1.044] | 1.016 [1.012, 1.019] | 1.032 [1.029, 1.036] | 1.016 [1.011, 1.020] | – |

#### IAAA: bending-angle-only family (comparison only: whether a one-angle refit is implementable is doubtful)

| quantization scenario | d0 [µm] | z0 [µm] | d0 ÷ unquantized, no cluster limit | z0 ÷ unquantized, no cluster limit | d0 ÷ bending-angle only, float (F/F/0/F) | z0 ÷ bending-angle only, float (F/F/0/F) |
|---|---|---|---|---|---|---|
| bending-angle only, float (F/F/0/F) | 81.8 ± 0.4 | 184.2 ± 1.5 | 1.010 [1.007, 1.012] | 1.006 [1.002, 1.009] | 1.000 [1.000, 1.000] | 1.000 [1.000, 1.000] |
| x 37.5um / y 37.5um / alpha 0 / beta 2b | 89.8 ± 0.4 | 188.8 ± 1.6 | 1.109 [1.103, 1.113] | 1.031 [1.026, 1.035] | 1.098 [1.094, 1.102] | 1.025 [1.021, 1.029] |
| x 37.5um / y 37.5um / alpha 0 / beta 3b | 89.5 ± 0.5 | 187.9 ± 1.6 | 1.105 [1.100, 1.109] | 1.026 [1.022, 1.031] | 1.094 [1.090, 1.099] | 1.020 [1.016, 1.024] |
| bending-angle only 6/6/0/4, sub-area | 89.4 ± 0.4 | 187.4 ± 1.6 | 1.103 [1.098, 1.108] | 1.023 [1.019, 1.028] | 1.093 [1.089, 1.097] | 1.018 [1.014, 1.022] |
| x 37.5um / y 37.5um / alpha 0 / beta 5b | 89.5 ± 0.4 | 187.3 ± 1.6 | 1.104 [1.099, 1.108] | 1.023 [1.018, 1.028] | 1.094 [1.089, 1.098] | 1.017 [1.013, 1.021] |
| x 37.5um / y 37.5um / alpha 0 / beta 6b | 89.5 ± 0.4 | 187.7 ± 1.6 | 1.105 [1.100, 1.109] | 1.025 [1.020, 1.030] | 1.094 [1.090, 1.098] | 1.019 [1.015, 1.023] |
| x 37.5um / y 37.5um / alpha 0 / beta 7b | 89.5 ± 0.4 | 187.4 ± 1.6 | 1.104 [1.098, 1.108] | 1.023 [1.019, 1.028] | 1.093 [1.089, 1.097] | 1.017 [1.014, 1.021] |
| x 150um / y 150um / alpha 0 / beta 4b | 129.4 ± 0.6 | 229.5 ± 1.7 | 1.596 [1.588, 1.605] | 1.253 [1.246, 1.261] | 1.581 [1.573, 1.589] | 1.246 [1.239, 1.253] |
| x 75um / y 75um / alpha 0 / beta 4b | 102.9 ± 0.5 | 198.0 ± 1.6 | 1.270 [1.264, 1.277] | 1.081 [1.076, 1.087] | 1.258 [1.253, 1.264] | 1.075 [1.070, 1.081] |
| x 18.75um / y 18.75um / alpha 0 / beta 4b | 83.7 ± 0.4 | 184.8 ± 1.7 | 1.032 [1.028, 1.036] | 1.009 [1.004, 1.012] | 1.023 [1.019, 1.026] | 1.003 [0.999, 1.006] |
| x 9.375um / y 9.375um / alpha 0 / beta 4b | 82.5 ± 0.5 | 184.1 ± 1.6 | 1.018 [1.015, 1.021] | 1.005 [1.001, 1.009] | 1.008 [1.006, 1.011] | 0.999 [0.997, 1.002] |
| x 37.5um / y 37.5um / alpha 0 / beta 2b, one global angle range | 89.6 ± 0.4 | 188.9 ± 1.6 | 1.105 [1.100, 1.109] | 1.032 [1.027, 1.036] | 1.095 [1.090, 1.098] | 1.026 [1.021, 1.030] |
| x 37.5um / y 37.5um / alpha 0 / beta 3b, one global angle range | 89.5 ± 0.4 | 187.9 ± 1.7 | 1.104 [1.099, 1.109] | 1.026 [1.022, 1.031] | 1.094 [1.090, 1.098] | 1.020 [1.017, 1.025] |
| 6/6/0/4 (x 37.5 µm, y 37.5 µm), one global angle range | 89.6 ± 0.4 | 187.1 ± 1.5 | 1.106 [1.101, 1.110] | 1.022 [1.017, 1.026] | 1.095 [1.091, 1.099] | 1.016 [1.012, 1.020] |
| x 37.5um / y 37.5um / alpha 0 / beta 5b, one global angle range | 89.4 ± 0.4 | 187.4 ± 1.6 | 1.103 [1.098, 1.107] | 1.023 [1.019, 1.028] | 1.093 [1.088, 1.097] | 1.017 [1.013, 1.021] |
| x 37.5um / y 37.5um / alpha 0 / beta 6b, one global angle range | 89.4 ± 0.4 | 187.3 ± 1.6 | 1.103 [1.098, 1.108] | 1.023 [1.018, 1.028] | 1.093 [1.089, 1.097] | 1.017 [1.013, 1.021] |
| x 37.5um / y 37.5um / alpha 0 / beta 7b, one global angle range | 89.4 ± 0.4 | 187.4 ± 1.6 | 1.104 [1.098, 1.108] | 1.023 [1.019, 1.028] | 1.093 [1.089, 1.097] | 1.018 [1.014, 1.022] |
| bending-angle only 6/6/0/4, whole sensor | 129.4 ± 0.6 | 229.5 ± 1.7 | 1.596 [1.588, 1.605] | 1.253 [1.246, 1.261] | 1.581 [1.573, 1.589] | 1.246 [1.239, 1.253] |

![bending family](results/fig/bending_family_{s}.png)

## 5. Controls

#### AAAA: controls (ratio = control ÷ its base quantization scenario, same tracks)

| control | base quantization scenario | d0 [µm] | d0 ratio | z0 [µm] | z0 ratio | correct cluster attached, innermost (base) |
|---|---|---|---|---|---|---|
| v3 window unchanged | 4/4/4/4, sub-area | 77.3 ± 0.3 | 1.004 [1.004, 1.005] | 117.9 ± 0.7 | 1.006 [1.006, 1.008] | 0.9198 (0.9245) |
| flagged angles unusable | 4/4/4/4, sub-area | 77.0 ± 0.3 | 1.000 [1.000, 1.001] | 117.3 ± 0.7 | 1.002 [1.001, 1.002] | 0.9246 (0.9245) |
| all clusters sent (no cap of three per sub-area) | 4/4/4/4, sub-area | 76.0 ± 0.3 | 0.987 [0.986, 0.988] | 115.4 ± 0.7 | 0.985 [0.984, 0.987] | 0.9437 (0.9245) |
| one global angle range | 4/4/4/4, sub-area | 77.1 ± 0.3 | 1.002 [1.000, 1.003] | 116.9 ± 0.7 | 0.998 [0.997, 1.000] | 0.9246 (0.9245) |
| v3 window unchanged | bending-angle only 6/6/0/4, sub-area | 43.4 ± 0.2 | 1.001 [1.001, 1.002] | 87.3 ± 0.7 | 1.003 [1.002, 1.004] | 0.9092 (0.9108) |
| flagged angles unusable | bending-angle only 6/6/0/4, sub-area | 43.4 ± 0.2 | 1.001 [1.000, 1.001] | 87.2 ± 0.7 | 1.002 [1.001, 1.002] | 0.9103 (0.9108) |
| all clusters sent (no cap of three per sub-area) | bending-angle only 6/6/0/4, sub-area | 42.8 ± 0.2 | 0.986 [0.985, 0.987] | 85.8 ± 0.6 | 0.985 [0.984, 0.986] | 0.9298 (0.9108) |
| one global angle range | bending-angle only 6/6/0/4, sub-area | 43.3 ± 0.2 | 0.999 [0.998, 1.000] | 87.1 ± 0.6 | 1.000 [0.999, 1.001] | 0.9112 (0.9108) |
| all clusters sent (no cap of three per sub-area) | network, float | 35.0 ± 0.2 | 0.984 [0.982, 0.985] | 82.6 ± 0.7 | 0.982 [0.981, 0.985] | 0.9247 (0.9058) |
| all clusters sent (no cap of three per sub-area) | 4/4/4/4, whole sensor | 180.1 ± 0.7 | 0.988 [0.987, 0.989] | 248.3 ± 1.1 | 0.985 [0.984, 0.986] | 0.9305 (0.9140) |
| all clusters sent (no cap of three per sub-area) | bending-angle only, float (F/F/0/F) | 35.1 ± 0.2 | 0.985 [0.983, 0.985] | 83.0 ± 0.7 | 0.982 [0.981, 0.984] | 0.9235 (0.9046) |
| no angles at all, float positions (F/F/0/0) | network, float | 35.9 ± 0.2 | 1.008 [1.006, 1.009] | 85.1 ± 0.7 | 1.012 [1.009, 1.015] | 0.9019 (0.9058) |
| 8/8/0/0 against float positions without angles | positions only, float (F/F/0/0) | 36.6 ± 0.2 | 1.019 [1.017, 1.022] | 85.2 ± 0.7 | 1.001 [0.999, 1.004] | 0.9022 (0.9019) |
| position errors scaled to the network (forecast; positions unchanged) | network, float | 36.0 ± 0.2 | 1.011 [1.009, 1.012] | 85.7 ± 0.7 | 1.020 [1.017, 1.023] | 0.8984 (0.9058) |
| position errors scaled to the network (forecast; positions unchanged) | bending-angle only, float (F/F/0/F) | 36.0 ± 0.2 | 1.011 [1.010, 1.013] | 86.2 ± 0.7 | 1.021 [1.017, 1.024] | 0.8974 (0.9046) |

#### AAAA: Gaussian noise in place of quantization (same single-hit variance), judged in RMS on forced refits

D = RMS(noise) ÷ RMS(quantized) − 1 on the clusters "unquantized, no cluster limit" accepted, residuals inside 5 × the 68 % width of "network, float"; minor if |D| > max(3 %, 3 sd). The 68 % width ratio is the expected shape effect (a uniform error has a 68 % width 1.18 × its RMS... of the added term only).

| point | quantity, cell | RMS noise [µm] | RMS quantized [µm] | D ± sd | flag |
|---|---|---|---|---|---|
| y step 150 um | d0, |eta| 0-1.1 | 53.4 | 54.4 | -0.018 ± 0.005 |  |
| y step 150 um | d0, |eta| 1.1-1.8 | 70.6 | 71.7 | -0.016 ± 0.006 |  |
| y step 150 um | d0, |eta| 1.8-2.4 | 88.9 | 89.9 | -0.011 ± 0.007 |  |
| y step 150 um | d0, forced 68 % width, noise / quantized (shape effect) | – | – | ratio 0.977 [0.973, 0.983] | |
| y step 150 um | d0, free-running 68 % width, noise / quantized | – | – | ratio 0.975 [0.970, 0.981] | |
| y step 150 um | z0, |eta| 0-1.1 | 45.8 | 45.7 | +0.001 ± 0.002 |  |
| y step 150 um | z0, |eta| 1.1-1.8 | 106.9 | 106.8 | +0.001 ± 0.005 |  |
| y step 150 um | z0, |eta| 1.8-2.4 | 265.1 | 264.2 | +0.003 ± 0.005 |  |
| y step 150 um | z0, forced 68 % width, noise / quantized (shape effect) | – | – | ratio 0.994 [0.989, 0.999] | |
| y step 150 um | z0, free-running 68 % width, noise / quantized | – | – | ratio 0.992 [0.987, 0.997] | |
| y step 37.5 um | d0, |eta| 0-1.1 | 33.5 | 33.5 | +0.000 ± 0.004 |  |
| y step 37.5 um | d0, |eta| 1.1-1.8 | 47.2 | 47.2 | +0.000 ± 0.005 |  |
| y step 37.5 um | d0, |eta| 1.8-2.4 | 62.7 | 62.9 | -0.004 ± 0.006 |  |
| y step 37.5 um | d0, forced 68 % width, noise / quantized (shape effect) | – | – | ratio 0.992 [0.988, 0.996] | |
| y step 37.5 um | d0, free-running 68 % width, noise / quantized | – | – | ratio 0.994 [0.990, 0.998] | |
| y step 37.5 um | z0, |eta| 0-1.1 | 45.3 | 45.2 | +0.002 ± 0.002 |  |
| y step 37.5 um | z0, |eta| 1.1-1.8 | 104.5 | 104.5 | +0.000 ± 0.003 |  |
| y step 37.5 um | z0, |eta| 1.8-2.4 | 258.1 | 257.4 | +0.003 ± 0.003 |  |
| y step 37.5 um | z0, forced 68 % width, noise / quantized (shape effect) | – | – | ratio 0.994 [0.991, 0.999] | |
| y step 37.5 um | z0, free-running 68 % width, noise / quantized | – | – | ratio 0.999 [0.995, 1.002] | |
| x step 150 um | d0, |eta| 0-1.1 | 28.1 | 28.1 | +0.001 ± 0.001 |  |
| x step 150 um | d0, |eta| 1.1-1.8 | 42.9 | 42.9 | +0.001 ± 0.002 |  |
| x step 150 um | d0, |eta| 1.8-2.4 | 58.8 | 58.8 | +0.001 ± 0.002 |  |
| x step 150 um | d0, forced 68 % width, noise / quantized (shape effect) | – | – | ratio 1.001 [0.999, 1.002] | |
| x step 150 um | d0, free-running 68 % width, noise / quantized | – | – | ratio 1.003 [1.001, 1.004] | |
| x step 150 um | z0, |eta| 0-1.1 | 68.0 | 68.6 | -0.009 ± 0.005 |  |
| x step 150 um | z0, |eta| 1.1-1.8 | 124.5 | 124.2 | +0.002 ± 0.006 |  |
| x step 150 um | z0, |eta| 1.8-2.4 | 279.8 | 279.9 | -0.000 ± 0.007 |  |
| x step 150 um | z0, forced 68 % width, noise / quantized (shape effect) | – | – | ratio 0.989 [0.984, 0.994] | |
| x step 150 um | z0, free-running 68 % width, noise / quantized | – | – | ratio 0.987 [0.982, 0.992] | |
| x step 37.5 um | d0, |eta| 0-1.1 | 28.1 | 28.1 | +0.000 ± 0.000 |  |
| x step 37.5 um | d0, |eta| 1.1-1.8 | 42.9 | 42.9 | -0.000 ± 0.001 |  |
| x step 37.5 um | d0, |eta| 1.8-2.4 | 58.8 | 58.7 | +0.001 ± 0.001 |  |
| x step 37.5 um | d0, forced 68 % width, noise / quantized (shape effect) | – | – | ratio 1.001 [1.000, 1.002] | |
| x step 37.5 um | d0, free-running 68 % width, noise / quantized | – | – | ratio 1.001 [1.000, 1.002] | |
| x step 37.5 um | z0, |eta| 0-1.1 | 47.7 | 47.6 | +0.002 ± 0.003 |  |
| x step 37.5 um | z0, |eta| 1.1-1.8 | 106.1 | 106.1 | -0.000 ± 0.003 |  |
| x step 37.5 um | z0, |eta| 1.8-2.4 | 259.1 | 258.9 | +0.000 ± 0.003 |  |
| x step 37.5 um | z0, forced 68 % width, noise / quantized (shape effect) | – | – | ratio 0.999 [0.996, 1.004] | |
| x step 37.5 um | z0, free-running 68 % width, noise / quantized | – | – | ratio 0.998 [0.994, 1.002] | |

#### AAAI: controls (ratio = control ÷ its base quantization scenario, same tracks)

| control | base quantization scenario | d0 [µm] | d0 ratio | z0 [µm] | z0 ratio | correct cluster attached, innermost (base) |
|---|---|---|---|---|---|---|
| v3 window unchanged | 4/4/4/4, sub-area | 78.9 ± 0.3 | 1.003 [1.003, 1.004] | 121.8 ± 0.8 | 1.006 [1.005, 1.007] | 0.9185 (0.9226) |
| flagged angles unusable | 4/4/4/4, sub-area | 78.7 ± 0.3 | 1.001 [1.000, 1.001] | 121.3 ± 0.8 | 1.002 [1.001, 1.002] | 0.9226 (0.9226) |
| all clusters sent (no cap of three per sub-area) | 4/4/4/4, sub-area | 77.6 ± 0.3 | 0.988 [0.987, 0.989] | 119.0 ± 0.7 | 0.983 [0.981, 0.984] | 0.9417 (0.9226) |
| one global angle range | 4/4/4/4, sub-area | 78.9 ± 0.3 | 1.003 [1.001, 1.004] | 121.3 ± 0.7 | 1.002 [1.000, 1.004] | 0.9216 (0.9226) |
| v3 window unchanged | bending-angle only 6/6/0/4, sub-area | 43.9 ± 0.2 | 1.002 [1.001, 1.002] | 88.7 ± 0.7 | 1.003 [1.002, 1.003] | 0.9082 (0.9096) |
| flagged angles unusable | bending-angle only 6/6/0/4, sub-area | 43.9 ± 0.2 | 1.000 [1.000, 1.001] | 88.6 ± 0.7 | 1.001 [1.001, 1.002] | 0.9093 (0.9096) |
| all clusters sent (no cap of three per sub-area) | bending-angle only 6/6/0/4, sub-area | 43.1 ± 0.2 | 0.983 [0.982, 0.984] | 86.8 ± 0.6 | 0.981 [0.979, 0.983] | 0.9288 (0.9096) |
| one global angle range | bending-angle only 6/6/0/4, sub-area | 43.8 ± 0.2 | 0.999 [0.998, 1.000] | 88.6 ± 0.7 | 1.001 [1.000, 1.003] | 0.9101 (0.9096) |
| all clusters sent (no cap of three per sub-area) | network, float | 35.1 ± 0.2 | 0.984 [0.982, 0.985] | 82.8 ± 0.7 | 0.979 [0.978, 0.982] | 0.9260 (0.9068) |
| all clusters sent (no cap of three per sub-area) | 4/4/4/4, whole sensor | 182.2 ± 0.7 | 0.989 [0.987, 0.989] | 252.1 ± 1.3 | 0.985 [0.983, 0.986] | 0.9257 (0.9093) |
| all clusters sent (no cap of three per sub-area) | bending-angle only, float (F/F/0/F) | 35.2 ± 0.2 | 0.983 [0.982, 0.984] | 83.5 ± 0.7 | 0.979 [0.977, 0.981] | 0.9230 (0.9039) |
| no angles at all, float positions (F/F/0/0) | network, float | 36.1 ± 0.2 | 1.013 [1.011, 1.014] | 86.2 ± 0.7 | 1.018 [1.016, 1.021] | 0.9004 (0.9068) |
| 8/8/0/0 against float positions without angles | positions only, float (F/F/0/0) | 36.7 ± 0.2 | 1.015 [1.013, 1.018] | 86.5 ± 0.7 | 1.004 [1.001, 1.007] | 0.9012 (0.9004) |
| position errors scaled to the network (forecast; positions unchanged) | network, float | 36.0 ± 0.2 | 1.008 [1.007, 1.011] | 86.0 ± 0.7 | 1.016 [1.013, 1.019] | 0.9011 (0.9068) |
| position errors scaled to the network (forecast; positions unchanged) | bending-angle only, float (F/F/0/F) | 36.1 ± 0.2 | 1.009 [1.007, 1.010] | 86.6 ± 0.6 | 1.015 [1.012, 1.019] | 0.8983 (0.9039) |

#### AAAI: Gaussian noise in place of quantization (same single-hit variance), judged in RMS on forced refits

D = RMS(noise) ÷ RMS(quantized) − 1 on the clusters "unquantized, no cluster limit" accepted, residuals inside 5 × the 68 % width of "network, float"; minor if |D| > max(3 %, 3 sd). The 68 % width ratio is the expected shape effect (a uniform error has a 68 % width 1.18 × its RMS... of the added term only).

| point | quantity, cell | RMS noise [µm] | RMS quantized [µm] | D ± sd | flag |
|---|---|---|---|---|---|
| y step 150 um | d0, |eta| 0-1.1 | 53.6 | 54.7 | -0.022 ± 0.004 |  |
| y step 150 um | d0, |eta| 1.1-1.8 | 70.3 | 71.5 | -0.016 ± 0.006 |  |
| y step 150 um | d0, |eta| 1.8-2.4 | 91.0 | 92.3 | -0.014 ± 0.008 |  |
| y step 150 um | d0, forced 68 % width, noise / quantized (shape effect) | – | – | ratio 0.973 [0.969, 0.978] | |
| y step 150 um | d0, free-running 68 % width, noise / quantized | – | – | ratio 0.971 [0.967, 0.976] | |
| y step 150 um | z0, |eta| 0-1.1 | 46.6 | 46.8 | -0.004 ± 0.002 |  |
| y step 150 um | z0, |eta| 1.1-1.8 | 106.2 | 106.0 | +0.002 ± 0.005 |  |
| y step 150 um | z0, |eta| 1.8-2.4 | 271.6 | 270.8 | +0.003 ± 0.005 |  |
| y step 150 um | z0, forced 68 % width, noise / quantized (shape effect) | – | – | ratio 0.993 [0.988, 0.997] | |
| y step 150 um | z0, free-running 68 % width, noise / quantized | – | – | ratio 0.993 [0.987, 0.998] | |
| y step 37.5 um | d0, |eta| 0-1.1 | 33.6 | 33.6 | -0.000 ± 0.004 |  |
| y step 37.5 um | d0, |eta| 1.1-1.8 | 47.1 | 47.0 | +0.001 ± 0.005 |  |
| y step 37.5 um | d0, |eta| 1.8-2.4 | 63.8 | 64.8 | -0.015 ± 0.006 |  |
| y step 37.5 um | d0, forced 68 % width, noise / quantized (shape effect) | – | – | ratio 0.992 [0.988, 0.996] | |
| y step 37.5 um | d0, free-running 68 % width, noise / quantized | – | – | ratio 0.993 [0.988, 0.997] | |
| y step 37.5 um | z0, |eta| 0-1.1 | 46.2 | 46.2 | -0.000 ± 0.002 |  |
| y step 37.5 um | z0, |eta| 1.1-1.8 | 103.7 | 103.5 | +0.002 ± 0.004 |  |
| y step 37.5 um | z0, |eta| 1.8-2.4 | 263.6 | 263.2 | +0.001 ± 0.003 |  |
| y step 37.5 um | z0, forced 68 % width, noise / quantized (shape effect) | – | – | ratio 0.996 [0.992, 0.999] | |
| y step 37.5 um | z0, free-running 68 % width, noise / quantized | – | – | ratio 0.998 [0.995, 1.002] | |
| x step 150 um | d0, |eta| 0-1.1 | 28.0 | 28.0 | +0.000 ± 0.000 |  |
| x step 150 um | d0, |eta| 1.1-1.8 | 42.6 | 42.6 | -0.001 ± 0.002 |  |
| x step 150 um | d0, |eta| 1.8-2.4 | 60.4 | 60.5 | -0.001 ± 0.003 |  |
| x step 150 um | d0, forced 68 % width, noise / quantized (shape effect) | – | – | ratio 1.000 [0.999, 1.002] | |
| x step 150 um | d0, free-running 68 % width, noise / quantized | – | – | ratio 1.002 [1.000, 1.003] | |
| x step 150 um | z0, |eta| 0-1.1 | 71.4 | 72.4 | -0.013 ± 0.005 |  |
| x step 150 um | z0, |eta| 1.1-1.8 | 123.7 | 123.9 | -0.002 ± 0.006 |  |
| x step 150 um | z0, |eta| 1.8-2.4 | 287.5 | 289.0 | -0.005 ± 0.007 |  |
| x step 150 um | z0, forced 68 % width, noise / quantized (shape effect) | – | – | ratio 0.988 [0.983, 0.993] | |
| x step 150 um | z0, free-running 68 % width, noise / quantized | – | – | ratio 0.987 [0.982, 0.992] | |
| x step 37.5 um | d0, |eta| 0-1.1 | 28.0 | 28.1 | -0.000 ± 0.000 |  |
| x step 37.5 um | d0, |eta| 1.1-1.8 | 42.5 | 42.5 | -0.000 ± 0.001 |  |
| x step 37.5 um | d0, |eta| 1.8-2.4 | 60.3 | 60.4 | -0.001 ± 0.001 |  |
| x step 37.5 um | d0, forced 68 % width, noise / quantized (shape effect) | – | – | ratio 1.001 [1.000, 1.002] | |
| x step 37.5 um | d0, free-running 68 % width, noise / quantized | – | – | ratio 0.999 [0.998, 1.001] | |
| x step 37.5 um | z0, |eta| 0-1.1 | 49.1 | 49.0 | +0.003 ± 0.003 |  |
| x step 37.5 um | z0, |eta| 1.1-1.8 | 105.3 | 105.5 | -0.001 ± 0.003 |  |
| x step 37.5 um | z0, |eta| 1.8-2.4 | 264.3 | 264.2 | +0.001 ± 0.004 |  |
| x step 37.5 um | z0, forced 68 % width, noise / quantized (shape effect) | – | – | ratio 1.001 [0.997, 1.005] | |
| x step 37.5 um | z0, free-running 68 % width, noise / quantized | – | – | ratio 0.998 [0.995, 1.002] | |

#### IAAA: controls (ratio = control ÷ its base quantization scenario, same tracks)

| control | base quantization scenario | d0 [µm] | d0 ratio | z0 [µm] | z0 ratio | correct cluster attached, innermost (base) |
|---|---|---|---|---|---|---|
| v3 window unchanged | 4/4/4/4, sub-area | 129.1 ± 0.6 | 1.003 [1.002, 1.003] | 228.5 ± 1.6 | 1.003 [1.003, 1.004] | 0.9489 (0.9513) |
| flagged angles unusable | 4/4/4/4, sub-area | 128.8 ± 0.6 | 1.000 [1.000, 1.001] | 227.4 ± 1.5 | 0.998 [0.998, 1.000] | 0.9519 (0.9513) |
| all clusters sent (no cap of three per sub-area) | 4/4/4/4, sub-area | 128.7 ± 0.6 | 0.999 [0.999, 1.000] | 227.4 ± 1.5 | 0.998 [0.998, 0.999] | 0.9530 (0.9513) |
| one global angle range | 4/4/4/4, sub-area | 129.0 ± 0.6 | 1.002 [1.000, 1.003] | 227.8 ± 1.5 | 1.000 [0.998, 1.002] | 0.9508 (0.9513) |
| v3 window unchanged | bending-angle only 6/6/0/4, sub-area | 89.5 ± 0.4 | 1.001 [1.001, 1.001] | 187.8 ± 1.6 | 1.002 [1.001, 1.003] | 0.9431 (0.9439) |
| flagged angles unusable | bending-angle only 6/6/0/4, sub-area | 89.6 ± 0.4 | 1.001 [1.001, 1.002] | 187.8 ± 1.6 | 1.002 [1.001, 1.003] | 0.9431 (0.9439) |
| all clusters sent (no cap of three per sub-area) | bending-angle only 6/6/0/4, sub-area | 89.3 ± 0.4 | 0.999 [0.999, 0.999] | 187.2 ± 1.5 | 0.999 [0.998, 0.999] | 0.9456 (0.9439) |
| one global angle range | bending-angle only 6/6/0/4, sub-area | 89.6 ± 0.4 | 1.002 [1.001, 1.003] | 187.1 ± 1.5 | 0.999 [0.996, 1.000] | 0.9438 (0.9439) |
| all clusters sent (no cap of three per sub-area) | network, float | 81.6 ± 0.4 | 0.999 [0.999, 1.000] | 183.0 ± 1.6 | 0.999 [0.999, 1.000] | 0.9445 (0.9427) |
| all clusters sent (no cap of three per sub-area) | 4/4/4/4, whole sensor | 253.1 ± 1.0 | 0.999 [0.999, 1.000] | 399.6 ± 2.6 | 0.999 [0.999, 1.000] | 0.9468 (0.9454) |
| all clusters sent (no cap of three per sub-area) | bending-angle only, float (F/F/0/F) | 81.7 ± 0.4 | 0.999 [0.999, 0.999] | 184.0 ± 1.5 | 0.999 [0.998, 0.999] | 0.9423 (0.9406) |
| no angles at all, float positions (F/F/0/0) | network, float | 82.3 ± 0.5 | 1.008 [1.005, 1.010] | 186.4 ± 1.6 | 1.017 [1.015, 1.022] | 0.9374 (0.9427) |
| 8/8/0/0 against float positions without angles | positions only, float (F/F/0/0) | 83.1 ± 0.5 | 1.010 [1.007, 1.012] | 186.5 ± 1.5 | 1.001 [0.998, 1.002] | 0.9377 (0.9374) |
| position errors scaled to the network (forecast; positions unchanged) | network, float | 82.7 ± 0.5 | 1.012 [1.011, 1.014] | 184.3 ± 1.7 | 1.006 [1.003, 1.009] | 0.9395 (0.9427) |
| position errors scaled to the network (forecast; positions unchanged) | bending-angle only, float (F/F/0/F) | 82.9 ± 0.5 | 1.013 [1.011, 1.015] | 185.3 ± 1.7 | 1.006 [1.003, 1.009] | 0.9373 (0.9406) |

#### IAAA: Gaussian noise in place of quantization (same single-hit variance), judged in RMS on forced refits

D = RMS(noise) ÷ RMS(quantized) − 1 on the clusters "unquantized, no cluster limit" accepted, residuals inside 5 × the 68 % width of "network, float"; minor if |D| > max(3 %, 3 sd). The 68 % width ratio is the expected shape effect (a uniform error has a 68 % width 1.18 × its RMS... of the added term only).

| point | quantity, cell | RMS noise [µm] | RMS quantized [µm] | D ± sd | flag |
|---|---|---|---|---|---|
| y step 150 um | d0, |eta| 0-1.1 | 93.8 | 94.0 | -0.003 ± 0.004 |  |
| y step 150 um | d0, |eta| 1.1-1.8 | 134.6 | 134.9 | -0.002 ± 0.006 |  |
| y step 150 um | d0, |eta| 1.8-2.4 | 189.5 | 189.6 | -0.001 ± 0.007 |  |
| y step 150 um | d0, forced 68 % width, noise / quantized (shape effect) | – | – | ratio 0.984 [0.979, 0.990] | |
| y step 150 um | d0, free-running 68 % width, noise / quantized | – | – | ratio 0.983 [0.978, 0.989] | |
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
| y step 37.5 um | z0, free-running 68 % width, noise / quantized | – | – | ratio 0.999 [0.997, 1.002] | |
| x step 150 um | d0, |eta| 0-1.1 | 61.9 | 61.9 | +0.000 ± 0.000 |  |
| x step 150 um | d0, |eta| 1.1-1.8 | 106.4 | 106.3 | +0.002 ± 0.001 |  |
| x step 150 um | d0, |eta| 1.8-2.4 | 149.4 | 148.9 | +0.003 ± 0.003 |  |
| x step 150 um | d0, forced 68 % width, noise / quantized (shape effect) | – | – | ratio 1.000 [0.998, 1.002] | |
| x step 150 um | d0, free-running 68 % width, noise / quantized | – | – | ratio 0.998 [0.996, 1.000] | |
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
| x step 37.5 um | z0, free-running 68 % width, noise / quantized | – | – | ratio 0.998 [0.994, 1.003] | |

## 6. b/c daughters, displaced tracks, and the |d0| separation

#### AAAA: the cap of three clusters per sub-area and the d0 of b/c daughters

Cap in this scan's quantization scenarios unless stated: three at random. d0 68 % half-width [µm] (ratio to "unquantized, no cluster limit" with 68 % band). "Forced" = the quantization scenario's measurements on the clusters "unquantized, no cluster limit" accepted (no hit choice, no cap).

| quantization scenario | b/c daughters, pT >= 5 GeV | b/c daughters, pT 2-5 GeV | prompt, all |
|---|---|---|---|
| unquantized, no cluster limit | 15.6 (1.000 [1.000, 1.000]; forced 1.000) | 29.7 (1.000 [1.000, 1.000]; forced 1.000) | 34.6 (1.000 [1.000, 1.000]; forced 1.000) |
| unquantized, no cluster limit, size-blind | 15.8 (1.014 [1.002, 1.037]; forced 1.030) | 29.8 (1.002 [0.987, 1.018]; forced 1.004) | 35.1 (1.013 [1.011, 1.015]; forced 1.017) |
| unquantized, no cluster limit, new angle table | 15.6 (1.001 [0.998, 1.013]; forced 1.000) | 29.7 (1.000 [0.987, 1.003]; forced 1.000) | 34.6 (1.001 [0.999, 1.002]; forced 1.000) |
| network, float | 17.5 (1.121 [1.088, 1.154]; forced 1.028) | 30.6 (1.030 [1.016, 1.067]; forced 1.005) | 35.6 (1.029 [1.026, 1.031]; forced 1.017) |
| x F / y F / alpha F / beta F, all clusters sent | 16.4 (1.051 [1.031, 1.077]; forced 1.028) | 29.7 (1.000 [0.984, 1.018]; forced 1.005) | 35.0 (1.012 [1.009, 1.014]; forced 1.017) |
| bending-angle only, float (F/F/0/F) | 17.2 (1.105 [1.072, 1.137]; forced 1.028) | 30.4 (1.024 [1.006, 1.053]; forced 1.005) | 35.6 (1.029 [1.027, 1.032]; forced 1.017) |
| x F / y F / alpha 0 / beta F, all clusters sent | 16.0 (1.031 [1.015, 1.058]; forced 1.028) | 29.4 (0.990 [0.975, 1.006]; forced 1.005) | 35.1 (1.014 [1.010, 1.015]; forced 1.017) |
| 4/4/4/4, sub-area | 58.1 (3.735 [3.634, 3.862]; forced 3.574) | 73.5 (2.476 [2.402, 2.569]; forced 2.452) | 77.0 (2.224 [2.211, 2.235]; forced 2.214) |
| 4/4/4/4 (x 150 µm, y 150 µm), all clusters sent | 56.0 (3.597 [3.500, 3.722]; forced 3.574) | 71.6 (2.411 [2.342, 2.504]; forced 2.452) | 76.0 (2.196 [2.183, 2.207]; forced 2.214) |
| bending-angle only 6/6/0/4, sub-area | 27.6 (1.774 [1.734, 1.835]; forced 1.667) | 40.0 (1.346 [1.304, 1.386]; forced 1.309) | 43.4 (1.253 [1.248, 1.258]; forced 1.241) |
| 6/6/0/4 (x 37.5 µm, y 37.5 µm), all clusters sent | 26.4 (1.695 [1.654, 1.744]; forced 1.667) | 38.9 (1.309 [1.278, 1.352]; forced 1.309) | 42.8 (1.236 [1.230, 1.241]; forced 1.241) |

- network, float, all clusters sent ÷ capped, b/c daughters, pT >= 5 GeV: 0.938 [0.922, 0.959] (-3.5 sd)
- network, float, all clusters sent ÷ capped, b/c daughters, pT 2-5 GeV: 0.970 [0.944, 0.979] (-1.7 sd)
- network, float, all clusters sent ÷ capped, prompt, all: 0.984 [0.982, 0.985] (-12.6 sd)
- bending-angle only, float (F/F/0/F), all clusters sent ÷ capped, b/c daughters, pT >= 5 GeV: 0.933 [0.919, 0.957] (-3.6 sd)
- bending-angle only, float (F/F/0/F), all clusters sent ÷ capped, b/c daughters, pT 2-5 GeV: 0.968 [0.947, 0.979] (-2.0 sd)
- bending-angle only, float (F/F/0/F), all clusters sent ÷ capped, prompt, all: 0.985 [0.983, 0.985] (-11.9 sd)
- 4/4/4/4, sub-area, all clusters sent ÷ capped, b/c daughters, pT >= 5 GeV: 0.963 [0.953, 0.974] (-3.3 sd)
- 4/4/4/4, sub-area, all clusters sent ÷ capped, b/c daughters, pT 2-5 GeV: 0.974 [0.965, 0.986] (-2.4 sd)
- 4/4/4/4, sub-area, all clusters sent ÷ capped, prompt, all: 0.987 [0.986, 0.988] (-12.5 sd)
- bending-angle only 6/6/0/4, sub-area, all clusters sent ÷ capped, b/c daughters, pT >= 5 GeV: 0.955 [0.941, 0.966] (-3.6 sd)
- bending-angle only 6/6/0/4, sub-area, all clusters sent ÷ capped, b/c daughters, pT 2-5 GeV: 0.972 [0.967, 0.991] (-2.3 sd)
- bending-angle only 6/6/0/4, sub-area, all clusters sent ÷ capped, prompt, all: 0.986 [0.985, 0.987] (-11.4 sd)

#### AAAA: b/c daughters and displaced tracks, d0 68 % half-width [µm] (ratio to "unquantized, no cluster limit" ± sd); |η| inclusive; per cell, not simultaneous

| quantization scenario | b/c daughters, pT 2-5 GeV (n = 1,380) | b/c daughters, pT >= 5 GeV (n = 2,153) | displaced inside IL1, pT 2-5 GeV (n = 2,586) | displaced inside IL1, pT >= 5 GeV (n = 317) | b/c daughters, all pT (n = 3,533) | displaced inside IL1, all pT (n = 2,903) | born beyond IL1, all pT (n = 4,577) |
|---|---|---|---|---|---|---|---|
| unquantized, no cluster limit | 29.7 (1.000 ± 0.000) | 15.6 (1.000 ± 0.000) | 35.9 (1.000 ± 0.000) | 17.0 (1.000 ± 0.000) | 20.7 (1.000 ± 0.000) | 33.3 (1.000 ± 0.000) | 1243.8 (1.000 ± 0.000) |
| unquantized, no cluster limit, size-blind | 29.8 (1.002 ± 0.017) | 15.8 (1.014 ± 0.018) | 36.5 (1.016 ± 0.013) | 16.2 (0.951 ± 0.042) | 21.4 (1.032 ± 0.016) | 34.5 (1.036 ± 0.012) | 1252.9 (1.007 ± 0.006) |
| unquantized, no cluster limit, new angle table | 29.7 (1.000 ± 0.009) | 15.6 (1.001 ± 0.009) | 36.0 (1.003 ± 0.009) | 17.8 (1.046 ± 0.024) | 20.8 (1.005 ± 0.007) | 33.5 (1.008 ± 0.009) | 1239.7 (0.997 ± 0.016) |
| network, float | 30.6 (1.030 ± 0.026) | 17.5 (1.121 ± 0.031) | 37.4 (1.042 ± 0.018) | 16.2 (0.951 ± 0.045) | 22.8 (1.100 ± 0.021) | 35.4 (1.064 ± 0.017) | 1236.4 (0.994 ± 0.020) |
| 4/4/4/4, sub-area | 73.5 (2.476 ± 0.089) | 58.1 (3.735 ± 0.121) | 77.8 (2.166 ± 0.066) | 59.4 (3.487 ± 0.385) | 63.4 (3.062 ± 0.091) | 76.4 (2.294 ± 0.069) | 1212.9 (0.975 ± 0.022) |
| 4/4/4/4, whole sensor | 171.6 (5.779 ± 0.226) | 148.1 (9.513 ± 0.319) | 193.0 (5.378 ± 0.187) | 144.7 (8.499 ± 0.664) | 159.3 (7.692 ± 0.229) | 188.1 (5.652 ± 0.176) | 1325.4 (1.066 ± 0.029) |
| bending-angle only 6/6/0/4, sub-area | 40.0 (1.346 ± 0.041) | 27.6 (1.774 ± 0.053) | 44.8 (1.247 ± 0.032) | 27.7 (1.624 ± 0.124) | 32.2 (1.555 ± 0.040) | 42.2 (1.267 ± 0.032) | 1204.8 (0.969 ± 0.021) |
| bending-angle only 6/6/0/4, whole sensor | 74.0 (2.492 ± 0.095) | 58.0 (3.728 ± 0.119) | 77.7 (2.164 ± 0.067) | 59.5 (3.492 ± 0.387) | 63.3 (3.059 ± 0.091) | 76.2 (2.289 ± 0.069) | 1178.3 (0.947 ± 0.022) |
| bending-angle only, float (F/F/0/F) | 30.4 (1.024 ± 0.024) | 17.2 (1.105 ± 0.031) | 37.5 (1.045 ± 0.019) | 16.1 (0.943 ± 0.046) | 22.8 (1.100 ± 0.021) | 35.5 (1.065 ± 0.017) | 1206.3 (0.970 ± 0.021) |
| positions only, float (F/F/0/0) | 30.6 (1.032 ± 0.024) | 16.7 (1.074 ± 0.027) | 37.6 (1.048 ± 0.019) | 16.2 (0.951 ± 0.045) | 22.6 (1.093 ± 0.020) | 35.6 (1.069 ± 0.017) | 1193.8 (0.960 ± 0.021) |
| 5/5/3/3 (x 75 µm, y 75 µm) | 51.4 (1.730 ± 0.072) | 38.9 (2.500 ± 0.076) | 57.6 (1.605 ± 0.046) | 38.1 (2.236 ± 0.178) | 42.8 (2.067 ± 0.057) | 54.8 (1.648 ± 0.044) | 1220.1 (0.981 ± 0.021) |
| 6/6/2/2 (x 37.5 µm, y 37.5 µm) | 39.9 (1.343 ± 0.041) | 27.8 (1.786 ± 0.054) | 44.9 (1.251 ± 0.031) | 27.7 (1.626 ± 0.122) | 32.0 (1.547 ± 0.039) | 42.6 (1.279 ± 0.032) | 1232.6 (0.991 ± 0.020) |
| 5/6/2/3 (x 75 µm, y 37.5 µm) | 40.0 (1.345 ± 0.043) | 27.9 (1.795 ± 0.057) | 44.5 (1.239 ± 0.030) | 29.0 (1.703 ± 0.132) | 32.2 (1.554 ± 0.040) | 42.7 (1.282 ± 0.032) | 1219.8 (0.981 ± 0.021) |
| 4/6/3/3 (x 150 µm, y 37.5 µm) | 39.5 (1.330 ± 0.041) | 27.5 (1.765 ± 0.054) | 44.7 (1.245 ± 0.033) | 28.0 (1.643 ± 0.130) | 31.6 (1.527 ± 0.039) | 42.1 (1.264 ± 0.034) | 1223.6 (0.984 ± 0.020) |
| 4/7/2/3 (x 150 µm, y 18.75 µm) | 33.0 (1.111 ± 0.035) | 20.4 (1.310 ± 0.044) | 38.3 (1.068 ± 0.023) | 20.7 (1.218 ± 0.101) | 25.4 (1.229 ± 0.030) | 36.1 (1.085 ± 0.022) | 1204.8 (0.969 ± 0.021) |
| 5/7/2/2 (x 75 µm, y 18.75 µm) | 32.8 (1.106 ± 0.034) | 20.5 (1.317 ± 0.043) | 38.2 (1.064 ± 0.023) | 22.1 (1.296 ± 0.101) | 25.8 (1.245 ± 0.031) | 35.7 (1.074 ± 0.022) | 1220.6 (0.981 ± 0.020) |
| 6/7/0/3 (x 37.5 µm, y 18.75 µm) | 33.6 (1.130 ± 0.037) | 20.5 (1.316 ± 0.044) | 38.6 (1.074 ± 0.022) | 20.5 (1.201 ± 0.103) | 25.7 (1.242 ± 0.031) | 36.1 (1.085 ± 0.022) | 1199.3 (0.964 ± 0.022) |
| bending-angle only 6/6/0/4, sub-area | 40.0 (1.346 ± 0.041) | 27.6 (1.774 ± 0.053) | 44.8 (1.247 ± 0.032) | 27.7 (1.624 ± 0.124) | 32.2 (1.555 ± 0.040) | 42.2 (1.267 ± 0.032) | 1204.8 (0.969 ± 0.021) |
| 7/7/0/2 (x 18.75 µm, y 18.75 µm) | 34.0 (1.144 ± 0.035) | 20.7 (1.332 ± 0.042) | 38.7 (1.077 ± 0.023) | 21.9 (1.284 ± 0.118) | 26.0 (1.256 ± 0.030) | 36.1 (1.085 ± 0.021) | 1215.4 (0.977 ± 0.021) |
| 8/8/0/0 (x 9.375 µm, y 9.375 µm) | 33.1 (1.116 ± 0.036) | 18.0 (1.160 ± 0.032) | 37.9 (1.057 ± 0.019) | 16.4 (0.965 ± 0.061) | 22.9 (1.106 ± 0.023) | 35.5 (1.066 ± 0.020) | 1190.4 (0.957 ± 0.021) |
| x F / y F / alpha F / beta F, all clusters sent | 29.7 (1.000 ± 0.018) | 16.4 (1.051 ± 0.023) | 36.6 (1.020 ± 0.016) | 16.2 (0.951 ± 0.043) | 21.4 (1.033 ± 0.018) | 34.7 (1.041 ± 0.015) | 1236.4 (0.994 ± 0.020) |
| 4/4/4/4 (x 150 µm, y 150 µm), all clusters sent | 71.6 (2.411 ± 0.083) | 56.0 (3.597 ± 0.118) | 77.0 (2.144 ± 0.065) | 56.8 (3.334 ± 0.371) | 61.2 (2.955 ± 0.079) | 75.4 (2.266 ± 0.068) | 1218.2 (0.979 ± 0.023) |

#### AAAA: b/c daughters and displaced tracks, z0 68 % half-width [µm] (ratio to "unquantized, no cluster limit" ± sd); |η| inclusive; per cell, not simultaneous

| quantization scenario | b/c daughters, pT 2-5 GeV (n = 1,380) | b/c daughters, pT >= 5 GeV (n = 2,153) | displaced inside IL1, pT 2-5 GeV (n = 2,586) | displaced inside IL1, pT >= 5 GeV (n = 317) | b/c daughters, all pT (n = 3,533) | displaced inside IL1, all pT (n = 2,903) | born beyond IL1, all pT (n = 4,577) |
|---|---|---|---|---|---|---|---|
| unquantized, no cluster limit | 60.9 (1.000 ± 0.000) | 36.2 (1.000 ± 0.000) | 88.3 (1.000 ± 0.000) | 37.4 (1.000 ± 0.000) | 45.5 (1.000 ± 0.000) | 81.2 (1.000 ± 0.000) | 3410.5 (1.000 ± 0.000) |
| unquantized, no cluster limit, size-blind | 59.7 (0.981 ± 0.015) | 36.1 (0.998 ± 0.013) | 87.4 (0.990 ± 0.016) | 35.7 (0.954 ± 0.037) | 45.1 (0.992 ± 0.011) | 80.2 (0.987 ± 0.014) | 3394.9 (0.995 ± 0.005) |
| unquantized, no cluster limit, new angle table | 61.0 (1.003 ± 0.012) | 36.8 (1.018 ± 0.010) | 88.2 (0.999 ± 0.011) | 37.8 (1.009 ± 0.019) | 46.0 (1.012 ± 0.008) | 81.4 (1.002 ± 0.012) | 3458.4 (1.014 ± 0.019) |
| network, float | 61.2 (1.005 ± 0.021) | 38.3 (1.059 ± 0.023) | 87.2 (0.988 ± 0.020) | 36.4 (0.972 ± 0.046) | 47.7 (1.050 ± 0.017) | 80.2 (0.987 ± 0.019) | 3391.8 (0.995 ± 0.026) |
| 4/4/4/4, sub-area | 100.3 (1.647 ± 0.073) | 78.9 (2.181 ± 0.072) | 117.9 (1.335 ± 0.048) | 78.1 (2.086 ± 0.147) | 85.7 (1.886 ± 0.050) | 112.6 (1.386 ± 0.052) | 3452.8 (1.012 ± 0.026) |
| 4/4/4/4, whole sensor | 238.2 (3.915 ± 0.182) | 201.2 (5.565 ± 0.208) | 262.7 (2.977 ± 0.116) | 182.5 (4.875 ± 0.457) | 212.5 (4.675 ± 0.138) | 252.7 (3.111 ± 0.130) | 3812.2 (1.118 ± 0.038) |
| bending-angle only 6/6/0/4, sub-area | 69.0 (1.134 ± 0.041) | 43.1 (1.193 ± 0.036) | 93.2 (1.057 ± 0.028) | 40.8 (1.091 ± 0.067) | 53.3 (1.172 ± 0.026) | 85.1 (1.048 ± 0.029) | 3068.7 (0.900 ± 0.025) |
| bending-angle only 6/6/0/4, whole sensor | 101.4 (1.666 ± 0.076) | 79.3 (2.192 ± 0.071) | 119.2 (1.351 ± 0.050) | 78.3 (2.090 ± 0.149) | 85.9 (1.890 ± 0.049) | 113.0 (1.391 ± 0.052) | 3172.2 (0.930 ± 0.029) |
| bending-angle only, float (F/F/0/F) | 61.7 (1.015 ± 0.022) | 38.1 (1.054 ± 0.023) | 90.9 (1.030 ± 0.021) | 37.2 (0.994 ± 0.045) | 47.8 (1.051 ± 0.017) | 83.2 (1.025 ± 0.020) | 3104.0 (0.910 ± 0.026) |
| positions only, float (F/F/0/0) | 62.3 (1.024 ± 0.022) | 38.8 (1.072 ± 0.022) | 89.8 (1.018 ± 0.020) | 38.1 (1.016 ± 0.046) | 47.8 (1.052 ± 0.017) | 81.8 (1.007 ± 0.018) | 3123.5 (0.916 ± 0.027) |
| 5/5/3/3 (x 75 µm, y 75 µm) | 80.2 (1.317 ± 0.049) | 54.2 (1.499 ± 0.045) | 100.4 (1.137 ± 0.032) | 47.5 (1.269 ± 0.093) | 63.1 (1.387 ± 0.033) | 93.8 (1.154 ± 0.035) | 3245.1 (0.951 ± 0.026) |
| 6/6/2/2 (x 37.5 µm, y 37.5 µm) | 69.5 (1.142 ± 0.040) | 43.5 (1.204 ± 0.035) | 93.3 (1.057 ± 0.029) | 41.5 (1.110 ± 0.067) | 53.8 (1.184 ± 0.027) | 85.6 (1.054 ± 0.028) | 3234.9 (0.949 ± 0.028) |
| 5/6/2/3 (x 75 µm, y 37.5 µm) | 78.2 (1.285 ± 0.046) | 54.5 (1.507 ± 0.045) | 100.1 (1.134 ± 0.032) | 47.8 (1.276 ± 0.082) | 61.5 (1.352 ± 0.031) | 93.0 (1.145 ± 0.033) | 3216.3 (0.943 ± 0.028) |
| 4/6/3/3 (x 150 µm, y 37.5 µm) | 101.4 (1.666 ± 0.067) | 77.1 (2.132 ± 0.074) | 121.9 (1.381 ± 0.047) | 76.2 (2.036 ± 0.135) | 85.2 (1.875 ± 0.050) | 115.8 (1.425 ± 0.053) | 3381.4 (0.991 ± 0.028) |
| 4/7/2/3 (x 150 µm, y 18.75 µm) | 98.2 (1.613 ± 0.071) | 77.5 (2.144 ± 0.069) | 122.8 (1.391 ± 0.049) | 78.7 (2.102 ± 0.130) | 84.4 (1.856 ± 0.049) | 115.7 (1.424 ± 0.054) | 3297.4 (0.967 ± 0.030) |
| 5/7/2/2 (x 75 µm, y 18.75 µm) | 78.5 (1.289 ± 0.045) | 54.4 (1.505 ± 0.041) | 101.0 (1.145 ± 0.032) | 49.9 (1.332 ± 0.087) | 61.8 (1.359 ± 0.031) | 93.0 (1.145 ± 0.034) | 3255.0 (0.954 ± 0.027) |
| 6/7/0/3 (x 37.5 µm, y 18.75 µm) | 67.0 (1.101 ± 0.035) | 42.8 (1.185 ± 0.031) | 93.2 (1.056 ± 0.029) | 42.4 (1.131 ± 0.069) | 52.2 (1.148 ± 0.023) | 83.8 (1.032 ± 0.030) | 3140.2 (0.921 ± 0.028) |
| bending-angle only 6/6/0/4, sub-area | 69.0 (1.134 ± 0.041) | 43.1 (1.193 ± 0.036) | 93.2 (1.057 ± 0.028) | 40.8 (1.091 ± 0.067) | 53.3 (1.172 ± 0.026) | 85.1 (1.048 ± 0.029) | 3068.7 (0.900 ± 0.025) |
| 7/7/0/2 (x 18.75 µm, y 18.75 µm) | 61.6 (1.011 ± 0.028) | 40.2 (1.112 ± 0.026) | 92.6 (1.049 ± 0.025) | 40.4 (1.080 ± 0.045) | 48.2 (1.060 ± 0.021) | 84.0 (1.034 ± 0.025) | 3240.8 (0.950 ± 0.026) |
| 8/8/0/0 (x 9.375 µm, y 9.375 µm) | 64.6 (1.062 ± 0.026) | 39.1 (1.082 ± 0.026) | 89.3 (1.012 ± 0.019) | 37.6 (1.004 ± 0.042) | 48.1 (1.059 ± 0.018) | 81.9 (1.009 ± 0.020) | 3115.7 (0.914 ± 0.026) |
| x F / y F / alpha F / beta F, all clusters sent | 59.3 (0.975 ± 0.018) | 35.8 (0.990 ± 0.016) | 85.9 (0.973 ± 0.020) | 35.2 (0.940 ± 0.042) | 45.2 (0.994 ± 0.014) | 78.3 (0.964 ± 0.018) | 3377.4 (0.990 ± 0.026) |
| 4/4/4/4 (x 150 µm, y 150 µm), all clusters sent | 96.5 (1.587 ± 0.069) | 75.0 (2.075 ± 0.066) | 115.8 (1.312 ± 0.045) | 74.7 (1.996 ± 0.147) | 82.1 (1.806 ± 0.049) | 110.6 (1.361 ± 0.051) | 3443.3 (1.010 ± 0.027) |

#### AAAA: secondary: separation of b/c-daughter tracks from prompt tracks (area under the curve), and prompt tails

Differences are to "unquantized, no cluster limit" with the paired bootstrap sd. The |d0| separation saturates on long-lived daughters, so it is also given for daughters with true |d0| < 200 µm.

| quantization scenario | by \|d0\| | by \|d0\|/σ(d0) | by \|d0\|, true \|d0\| < 200 µm | by \|d0\|/σ(d0), true \|d0\| < 200 µm | prompt share with \|d0 − true\| > 100 µm |
|---|---|---|---|---|---|
| unquantized, no cluster limit | 0.7925 (+0.0000 ± 0.0000) | 0.8681 (+0.0000 ± 0.0000) | 0.6970 (+0.0000 ± 0.0000) | 0.8028 (+0.0000 ± 0.0000) | 0.0909 ± 0.0011 |
| unquantized, no cluster limit, size-blind | 0.7889 (-0.0036 ± 0.0011) | 0.8648 (-0.0034 ± 0.0015) | 0.6917 (-0.0053 ± 0.0017) | 0.7977 (-0.0052 ± 0.0024) | 0.0957 ± 0.0011 |
| unquantized, no cluster limit, new angle table | 0.7911 (-0.0014 ± 0.0006) | 0.8668 (-0.0013 ± 0.0006) | 0.6950 (-0.0020 ± 0.0008) | 0.8009 (-0.0019 ± 0.0009) | 0.0915 ± 0.0011 |
| network, float | 0.7876 (-0.0050 ± 0.0016) | 0.8566 (-0.0115 ± 0.0022) | 0.6906 (-0.0064 ± 0.0025) | 0.7864 (-0.0165 ± 0.0034) | 0.0983 ± 0.0011 |
| 4/4/4/4, sub-area | 0.7337 (-0.0588 ± 0.0038) | 0.7679 (-0.1002 ± 0.0043) | 0.6051 (-0.0919 ± 0.0060) | 0.6530 (-0.1498 ± 0.0066) | 0.2097 ± 0.0016 |
| 4/4/4/4, whole sensor | 0.6333 (-0.1592 ± 0.0053) | 0.6722 (-0.1960 ± 0.0056) | 0.4925 (-0.2045 ± 0.0076) | 0.5421 (-0.2607 ± 0.0078) | 0.5786 ± 0.0019 |
| bending-angle only 6/6/0/4, sub-area | 0.7800 (-0.0125 ± 0.0028) | 0.8266 (-0.0415 ± 0.0034) | 0.6786 (-0.0185 ± 0.0045) | 0.7416 (-0.0612 ± 0.0054) | 0.1039 ± 0.0012 |
| bending-angle only 6/6/0/4, whole sensor | 0.7323 (-0.0602 ± 0.0038) | 0.7662 (-0.1019 ± 0.0043) | 0.6036 (-0.0934 ± 0.0060) | 0.6507 (-0.1521 ± 0.0066) | 0.2132 ± 0.0016 |
| bending-angle only, float (F/F/0/F) | 0.7871 (-0.0055 ± 0.0016) | 0.8556 (-0.0126 ± 0.0022) | 0.6904 (-0.0067 ± 0.0025) | 0.7856 (-0.0173 ± 0.0034) | 0.0990 ± 0.0011 |
| positions only, float (F/F/0/0) | 0.7852 (-0.0073 ± 0.0015) | 0.8544 (-0.0137 ± 0.0021) | 0.6884 (-0.0086 ± 0.0023) | 0.7840 (-0.0189 ± 0.0032) | 0.1021 ± 0.0012 |
| 5/5/3/3 (x 75 µm, y 75 µm) | 0.7610 (-0.0315 ± 0.0038) | 0.8000 (-0.0681 ± 0.0045) | 0.6480 (-0.0490 ± 0.0059) | 0.7015 (-0.1014 ± 0.0069) | 0.1257 ± 0.0014 |
| 6/6/2/2 (x 37.5 µm, y 37.5 µm) | 0.7791 (-0.0134 ± 0.0028) | 0.8262 (-0.0420 ± 0.0035) | 0.6775 (-0.0195 ± 0.0045) | 0.7418 (-0.0611 ± 0.0054) | 0.1045 ± 0.0012 |
| 5/6/2/3 (x 75 µm, y 37.5 µm) | 0.7795 (-0.0130 ± 0.0028) | 0.8264 (-0.0418 ± 0.0034) | 0.6778 (-0.0192 ± 0.0044) | 0.7423 (-0.0605 ± 0.0053) | 0.1026 ± 0.0012 |
| 4/6/3/3 (x 150 µm, y 37.5 µm) | 0.7817 (-0.0108 ± 0.0029) | 0.8283 (-0.0399 ± 0.0035) | 0.6802 (-0.0168 ± 0.0046) | 0.7440 (-0.0589 ± 0.0054) | 0.1005 ± 0.0012 |
| 4/7/2/3 (x 150 µm, y 18.75 µm) | 0.7870 (-0.0055 ± 0.0023) | 0.8454 (-0.0228 ± 0.0031) | 0.6893 (-0.0078 ± 0.0036) | 0.7706 (-0.0323 ± 0.0047) | 0.0970 ± 0.0012 |
| 5/7/2/2 (x 75 µm, y 18.75 µm) | 0.7859 (-0.0066 ± 0.0023) | 0.8449 (-0.0232 ± 0.0030) | 0.6882 (-0.0088 ± 0.0035) | 0.7699 (-0.0329 ± 0.0046) | 0.0992 ± 0.0012 |
| 6/7/0/3 (x 37.5 µm, y 18.75 µm) | 0.7853 (-0.0072 ± 0.0023) | 0.8439 (-0.0243 ± 0.0029) | 0.6870 (-0.0100 ± 0.0035) | 0.7673 (-0.0355 ± 0.0046) | 0.1003 ± 0.0012 |
| bending-angle only 6/6/0/4, sub-area | 0.7800 (-0.0125 ± 0.0028) | 0.8266 (-0.0415 ± 0.0034) | 0.6786 (-0.0185 ± 0.0045) | 0.7416 (-0.0612 ± 0.0054) | 0.1039 ± 0.0012 |
| 7/7/0/2 (x 18.75 µm, y 18.75 µm) | 0.7844 (-0.0081 ± 0.0022) | 0.8436 (-0.0246 ± 0.0030) | 0.6862 (-0.0108 ± 0.0035) | 0.7673 (-0.0355 ± 0.0046) | 0.1018 ± 0.0012 |
| 8/8/0/0 (x 9.375 µm, y 9.375 µm) | 0.7827 (-0.0098 ± 0.0019) | 0.8478 (-0.0204 ± 0.0025) | 0.6845 (-0.0126 ± 0.0030) | 0.7737 (-0.0291 ± 0.0038) | 0.1022 ± 0.0012 |
| x F / y F / alpha F / beta F, all clusters sent | 0.7881 (-0.0045 ± 0.0014) | 0.8636 (-0.0045 ± 0.0018) | 0.6913 (-0.0057 ± 0.0021) | 0.7967 (-0.0061 ± 0.0028) | 0.0956 ± 0.0011 |
| 4/4/4/4 (x 150 µm, y 150 µm), all clusters sent | 0.7329 (-0.0596 ± 0.0038) | 0.7702 (-0.0980 ± 0.0044) | 0.6035 (-0.0935 ± 0.0059) | 0.6562 (-0.1467 ± 0.0067) | 0.2042 ± 0.0016 |

#### AAAI: the cap of three clusters per sub-area and the d0 of b/c daughters

Cap in this scan's quantization scenarios unless stated: three at random. d0 68 % half-width [µm] (ratio to "unquantized, no cluster limit" with 68 % band). "Forced" = the quantization scenario's measurements on the clusters "unquantized, no cluster limit" accepted (no hit choice, no cap).

| quantization scenario | b/c daughters, pT >= 5 GeV | b/c daughters, pT 2-5 GeV | prompt, all |
|---|---|---|---|
| unquantized, no cluster limit | 15.8 (1.000 [1.000, 1.000]; forced 1.000) | 29.8 (1.000 [1.000, 1.000]; forced 1.000) | 34.6 (1.000 [1.000, 1.000]; forced 1.000) |
| unquantized, no cluster limit, size-blind | 16.2 (1.025 [1.014, 1.052]; forced 1.022) | 29.9 (1.003 [0.985, 1.021]; forced 1.013) | 35.2 (1.016 [1.014, 1.018]; forced 1.018) |
| unquantized, no cluster limit, new angle table | 15.8 (1.000 [0.992, 1.007]; forced 1.000) | 29.8 (0.998 [0.985, 1.001]; forced 1.002) | 34.6 (1.000 [0.999, 1.001]; forced 1.000) |
| network, float | 17.5 (1.109 [1.076, 1.134]; forced 1.022) | 31.3 (1.050 [1.016, 1.069]; forced 1.013) | 35.7 (1.030 [1.028, 1.033]; forced 1.018) |
| x F / y F / alpha F / beta F, all clusters sent | 16.5 (1.043 [1.024, 1.069]; forced 1.022) | 29.7 (0.995 [0.974, 1.015]; forced 1.013) | 35.1 (1.014 [1.011, 1.016]; forced 1.018) |
| bending-angle only, float (F/F/0/F) | 17.2 (1.089 [1.059, 1.120]; forced 1.022) | 31.6 (1.059 [1.024, 1.078]; forced 1.013) | 35.8 (1.034 [1.032, 1.037]; forced 1.018) |
| x F / y F / alpha 0 / beta F, all clusters sent | 16.1 (1.019 [1.008, 1.045]; forced 1.022) | 29.7 (0.996 [0.975, 1.015]; forced 1.013) | 35.2 (1.017 [1.015, 1.020]; forced 1.018) |
| 4/4/4/4, sub-area | 58.8 (3.728 [3.627, 3.848]; forced 3.569) | 74.1 (2.482 [2.392, 2.573]; forced 2.436) | 78.6 (2.270 [2.258, 2.282]; forced 2.244) |
| 4/4/4/4 (x 150 µm, y 150 µm), all clusters sent | 56.9 (3.607 [3.496, 3.712]; forced 3.569) | 72.3 (2.422 [2.340, 2.503]; forced 2.436) | 77.6 (2.242 [2.230, 2.254]; forced 2.244) |
| bending-angle only 6/6/0/4, sub-area | 27.6 (1.746 [1.703, 1.804]; forced 1.674) | 40.1 (1.344 [1.290, 1.385]; forced 1.318) | 43.9 (1.266 [1.260, 1.272]; forced 1.244) |
| 6/6/0/4 (x 37.5 µm, y 37.5 µm), all clusters sent | 26.4 (1.674 [1.635, 1.719]; forced 1.674) | 38.7 (1.295 [1.259, 1.340]; forced 1.318) | 43.1 (1.244 [1.239, 1.250]; forced 1.244) |

- network, float, all clusters sent ÷ capped, b/c daughters, pT >= 5 GeV: 0.941 [0.930, 0.963] (-3.5 sd)
- network, float, all clusters sent ÷ capped, b/c daughters, pT 2-5 GeV: 0.948 [0.936, 0.971] (-3.1 sd)
- network, float, all clusters sent ÷ capped, prompt, all: 0.984 [0.982, 0.985] (-11.4 sd)
- bending-angle only, float (F/F/0/F), all clusters sent ÷ capped, b/c daughters, pT >= 5 GeV: 0.935 [0.924, 0.961] (-3.5 sd)
- bending-angle only, float (F/F/0/F), all clusters sent ÷ capped, b/c daughters, pT 2-5 GeV: 0.940 [0.929, 0.964] (-3.4 sd)
- bending-angle only, float (F/F/0/F), all clusters sent ÷ capped, prompt, all: 0.983 [0.982, 0.984] (-12.9 sd)
- 4/4/4/4, sub-area, all clusters sent ÷ capped, b/c daughters, pT >= 5 GeV: 0.967 [0.953, 0.975] (-3.1 sd)
- 4/4/4/4, sub-area, all clusters sent ÷ capped, b/c daughters, pT 2-5 GeV: 0.976 [0.966, 0.987] (-2.2 sd)
- 4/4/4/4, sub-area, all clusters sent ÷ capped, prompt, all: 0.988 [0.987, 0.989] (-12.3 sd)
- bending-angle only 6/6/0/4, sub-area, all clusters sent ÷ capped, b/c daughters, pT >= 5 GeV: 0.959 [0.945, 0.970] (-3.0 sd)
- bending-angle only 6/6/0/4, sub-area, all clusters sent ÷ capped, b/c daughters, pT 2-5 GeV: 0.964 [0.958, 0.985] (-2.8 sd)
- bending-angle only 6/6/0/4, sub-area, all clusters sent ÷ capped, prompt, all: 0.983 [0.982, 0.984] (-14.0 sd)

#### AAAI: b/c daughters and displaced tracks, d0 68 % half-width [µm] (ratio to "unquantized, no cluster limit" ± sd); |η| inclusive; per cell, not simultaneous

| quantization scenario | b/c daughters, pT 2-5 GeV (n = 1,380) | b/c daughters, pT >= 5 GeV (n = 2,153) | displaced inside IL1, pT 2-5 GeV (n = 2,586) | displaced inside IL1, pT >= 5 GeV (n = 317) | b/c daughters, all pT (n = 3,533) | displaced inside IL1, all pT (n = 2,903) | born beyond IL1, all pT (n = 4,577) |
|---|---|---|---|---|---|---|---|
| unquantized, no cluster limit | 29.8 (1.000 ± 0.000) | 15.8 (1.000 ± 0.000) | 36.4 (1.000 ± 0.000) | 16.6 (1.000 ± 0.000) | 20.8 (1.000 ± 0.000) | 34.2 (1.000 ± 0.000) | 1352.2 (1.000 ± 0.000) |
| unquantized, no cluster limit, size-blind | 29.9 (1.003 ± 0.019) | 16.2 (1.025 ± 0.019) | 37.0 (1.015 ± 0.010) | 16.2 (0.979 ± 0.040) | 21.7 (1.045 ± 0.016) | 35.0 (1.023 ± 0.011) | 1353.6 (1.001 ± 0.005) |
| unquantized, no cluster limit, new angle table | 29.8 (0.998 ± 0.010) | 15.8 (1.000 ± 0.008) | 36.8 (1.010 ± 0.009) | 17.2 (1.040 ± 0.033) | 20.9 (1.006 ± 0.007) | 34.6 (1.011 ± 0.008) | 1351.5 (0.999 ± 0.013) |
| network, float | 31.3 (1.050 ± 0.026) | 17.5 (1.109 ± 0.029) | 37.5 (1.030 ± 0.017) | 16.0 (0.969 ± 0.043) | 22.7 (1.091 ± 0.021) | 35.5 (1.037 ± 0.017) | 1367.9 (1.012 ± 0.019) |
| 4/4/4/4, sub-area | 74.1 (2.482 ± 0.096) | 58.8 (3.728 ± 0.111) | 79.7 (2.190 ± 0.063) | 64.4 (3.890 ± 0.354) | 65.7 (3.163 ± 0.097) | 78.2 (2.285 ± 0.063) | 1365.5 (1.010 ± 0.022) |
| 4/4/4/4, whole sensor | 179.6 (6.018 ± 0.238) | 152.8 (9.684 ± 0.358) | 196.7 (5.404 ± 0.170) | 154.8 (9.351 ± 0.751) | 164.4 (7.912 ± 0.253) | 191.6 (5.601 ± 0.162) | 1438.2 (1.064 ± 0.029) |
| bending-angle only 6/6/0/4, sub-area | 40.1 (1.344 ± 0.045) | 27.6 (1.746 ± 0.053) | 45.1 (1.238 ± 0.029) | 28.1 (1.698 ± 0.151) | 32.5 (1.563 ± 0.043) | 42.8 (1.250 ± 0.031) | 1318.0 (0.975 ± 0.022) |
| bending-angle only 6/6/0/4, whole sensor | 75.3 (2.523 ± 0.103) | 58.8 (3.728 ± 0.111) | 79.4 (2.181 ± 0.065) | 65.0 (3.927 ± 0.354) | 66.0 (3.177 ± 0.096) | 77.7 (2.272 ± 0.064) | 1313.5 (0.971 ± 0.023) |
| bending-angle only, float (F/F/0/F) | 31.6 (1.059 ± 0.027) | 17.2 (1.089 ± 0.031) | 37.7 (1.036 ± 0.017) | 16.0 (0.969 ± 0.042) | 22.7 (1.091 ± 0.022) | 35.5 (1.039 ± 0.016) | 1321.1 (0.977 ± 0.021) |
| positions only, float (F/F/0/0) | 31.6 (1.060 ± 0.027) | 17.0 (1.078 ± 0.030) | 37.5 (1.031 ± 0.016) | 16.4 (0.991 ± 0.046) | 22.7 (1.092 ± 0.021) | 35.6 (1.042 ± 0.016) | 1294.8 (0.958 ± 0.021) |
| 5/5/3/3 (x 75 µm, y 75 µm) | 52.4 (1.754 ± 0.066) | 39.8 (2.525 ± 0.073) | 57.6 (1.583 ± 0.044) | 38.5 (2.327 ± 0.182) | 43.8 (2.106 ± 0.059) | 55.2 (1.615 ± 0.043) | 1298.5 (0.960 ± 0.019) |
| 6/6/2/2 (x 37.5 µm, y 37.5 µm) | 40.4 (1.354 ± 0.044) | 28.0 (1.776 ± 0.055) | 45.3 (1.243 ± 0.028) | 28.0 (1.693 ± 0.141) | 32.4 (1.561 ± 0.042) | 43.1 (1.259 ± 0.031) | 1341.8 (0.992 ± 0.018) |
| 5/6/2/3 (x 75 µm, y 37.5 µm) | 39.7 (1.329 ± 0.044) | 27.8 (1.765 ± 0.058) | 44.9 (1.234 ± 0.027) | 28.3 (1.711 ± 0.142) | 32.6 (1.570 ± 0.042) | 43.0 (1.258 ± 0.029) | 1308.6 (0.968 ± 0.020) |
| 4/6/3/3 (x 150 µm, y 37.5 µm) | 39.7 (1.330 ± 0.045) | 27.8 (1.760 ± 0.054) | 45.2 (1.241 ± 0.029) | 28.6 (1.728 ± 0.155) | 31.9 (1.537 ± 0.043) | 42.9 (1.254 ± 0.029) | 1308.6 (0.968 ± 0.021) |
| 4/7/2/3 (x 150 µm, y 18.75 µm) | 32.7 (1.096 ± 0.035) | 20.6 (1.309 ± 0.040) | 39.1 (1.073 ± 0.022) | 20.9 (1.259 ± 0.081) | 25.5 (1.226 ± 0.031) | 36.9 (1.080 ± 0.023) | 1318.9 (0.975 ± 0.020) |
| 5/7/2/2 (x 75 µm, y 18.75 µm) | 33.3 (1.117 ± 0.036) | 21.0 (1.332 ± 0.042) | 38.4 (1.055 ± 0.022) | 21.2 (1.282 ± 0.086) | 25.9 (1.246 ± 0.031) | 36.6 (1.069 ± 0.021) | 1336.0 (0.988 ± 0.019) |
| 6/7/0/3 (x 37.5 µm, y 18.75 µm) | 34.1 (1.143 ± 0.038) | 20.7 (1.312 ± 0.039) | 38.6 (1.061 ± 0.021) | 20.4 (1.233 ± 0.081) | 25.8 (1.243 ± 0.031) | 36.6 (1.071 ± 0.021) | 1313.4 (0.971 ± 0.020) |
| bending-angle only 6/6/0/4, sub-area | 40.1 (1.344 ± 0.045) | 27.6 (1.746 ± 0.053) | 45.1 (1.238 ± 0.029) | 28.1 (1.698 ± 0.151) | 32.5 (1.563 ± 0.043) | 42.8 (1.250 ± 0.031) | 1318.0 (0.975 ± 0.022) |
| 7/7/0/2 (x 18.75 µm, y 18.75 µm) | 33.8 (1.134 ± 0.036) | 20.9 (1.326 ± 0.039) | 38.8 (1.066 ± 0.022) | 21.3 (1.286 ± 0.089) | 25.8 (1.242 ± 0.031) | 36.5 (1.067 ± 0.020) | 1324.8 (0.980 ± 0.023) |
| 8/8/0/0 (x 9.375 µm, y 9.375 µm) | 33.1 (1.110 ± 0.035) | 18.5 (1.170 ± 0.033) | 38.3 (1.051 ± 0.017) | 17.2 (1.039 ± 0.070) | 23.3 (1.120 ± 0.024) | 36.2 (1.058 ± 0.020) | 1293.6 (0.957 ± 0.021) |
| x F / y F / alpha F / beta F, all clusters sent | 29.7 (0.995 ± 0.021) | 16.5 (1.043 ± 0.022) | 36.8 (1.010 ± 0.016) | 16.0 (0.969 ± 0.042) | 21.6 (1.040 ± 0.017) | 34.8 (1.017 ± 0.017) | 1357.3 (1.004 ± 0.018) |
| 4/4/4/4 (x 150 µm, y 150 µm), all clusters sent | 72.3 (2.422 ± 0.088) | 56.9 (3.607 ± 0.108) | 78.8 (2.165 ± 0.061) | 61.6 (3.723 ± 0.360) | 62.6 (3.013 ± 0.092) | 77.2 (2.256 ± 0.062) | 1364.2 (1.009 ± 0.022) |

#### AAAI: b/c daughters and displaced tracks, z0 68 % half-width [µm] (ratio to "unquantized, no cluster limit" ± sd); |η| inclusive; per cell, not simultaneous

| quantization scenario | b/c daughters, pT 2-5 GeV (n = 1,380) | b/c daughters, pT >= 5 GeV (n = 2,153) | displaced inside IL1, pT 2-5 GeV (n = 2,586) | displaced inside IL1, pT >= 5 GeV (n = 317) | b/c daughters, all pT (n = 3,533) | displaced inside IL1, all pT (n = 2,903) | born beyond IL1, all pT (n = 4,577) |
|---|---|---|---|---|---|---|---|
| unquantized, no cluster limit | 63.2 (1.000 ± 0.000) | 40.2 (1.000 ± 0.000) | 89.1 (1.000 ± 0.000) | 40.6 (1.000 ± 0.000) | 48.5 (1.000 ± 0.000) | 82.7 (1.000 ± 0.000) | 3718.1 (1.000 ± 0.000) |
| unquantized, no cluster limit, size-blind | 61.9 (0.980 ± 0.014) | 40.0 (0.994 ± 0.011) | 91.0 (1.021 ± 0.017) | 40.7 (1.002 ± 0.032) | 47.9 (0.986 ± 0.011) | 81.8 (0.989 ± 0.015) | 3718.0 (1.000 ± 0.005) |
| unquantized, no cluster limit, new angle table | 63.4 (1.004 ± 0.011) | 40.7 (1.011 ± 0.012) | 89.9 (1.009 ± 0.012) | 39.7 (0.978 ± 0.021) | 49.2 (1.014 ± 0.009) | 82.9 (1.002 ± 0.011) | 3743.5 (1.007 ± 0.019) |
| network, float | 64.6 (1.022 ± 0.025) | 41.8 (1.039 ± 0.020) | 90.3 (1.014 ± 0.021) | 41.3 (1.017 ± 0.045) | 50.9 (1.049 ± 0.017) | 83.0 (1.003 ± 0.019) | 3784.8 (1.018 ± 0.025) |
| 4/4/4/4, sub-area | 107.8 (1.705 ± 0.075) | 82.8 (2.057 ± 0.053) | 124.8 (1.400 ± 0.050) | 81.7 (2.011 ± 0.133) | 89.6 (1.847 ± 0.051) | 117.1 (1.415 ± 0.049) | 3819.5 (1.027 ± 0.028) |
| 4/4/4/4, whole sensor | 244.6 (3.872 ± 0.170) | 205.7 (5.112 ± 0.163) | 262.2 (2.942 ± 0.122) | 186.9 (4.598 ± 0.413) | 215.6 (4.442 ± 0.127) | 249.9 (3.020 ± 0.126) | 4153.5 (1.117 ± 0.036) |
| bending-angle only 6/6/0/4, sub-area | 72.2 (1.143 ± 0.042) | 47.7 (1.186 ± 0.028) | 94.9 (1.065 ± 0.028) | 45.7 (1.124 ± 0.055) | 56.7 (1.168 ± 0.024) | 88.0 (1.064 ± 0.028) | 3544.2 (0.953 ± 0.028) |
| bending-angle only 6/6/0/4, whole sensor | 108.2 (1.713 ± 0.071) | 82.9 (2.060 ± 0.054) | 124.5 (1.397 ± 0.051) | 82.6 (2.033 ± 0.137) | 89.8 (1.850 ± 0.051) | 116.9 (1.412 ± 0.050) | 3646.4 (0.981 ± 0.027) |
| bending-angle only, float (F/F/0/F) | 66.3 (1.049 ± 0.025) | 42.3 (1.052 ± 0.021) | 93.0 (1.043 ± 0.021) | 41.3 (1.016 ± 0.044) | 51.4 (1.058 ± 0.017) | 84.6 (1.023 ± 0.020) | 3580.4 (0.963 ± 0.026) |
| positions only, float (F/F/0/0) | 66.4 (1.051 ± 0.024) | 42.5 (1.057 ± 0.020) | 93.0 (1.043 ± 0.021) | 41.9 (1.031 ± 0.042) | 51.4 (1.059 ± 0.017) | 84.1 (1.017 ± 0.021) | 3425.4 (0.921 ± 0.023) |
| 5/5/3/3 (x 75 µm, y 75 µm) | 82.2 (1.301 ± 0.049) | 59.4 (1.476 ± 0.040) | 101.8 (1.142 ± 0.031) | 57.9 (1.424 ± 0.099) | 67.9 (1.399 ± 0.037) | 95.1 (1.149 ± 0.032) | 3554.9 (0.956 ± 0.025) |
| 6/6/2/2 (x 37.5 µm, y 37.5 µm) | 72.2 (1.142 ± 0.043) | 48.1 (1.194 ± 0.028) | 95.7 (1.074 ± 0.029) | 47.2 (1.162 ± 0.057) | 57.2 (1.179 ± 0.025) | 87.8 (1.062 ± 0.028) | 3531.3 (0.950 ± 0.025) |
| 5/6/2/3 (x 75 µm, y 37.5 µm) | 81.9 (1.296 ± 0.046) | 59.8 (1.486 ± 0.037) | 102.3 (1.148 ± 0.032) | 57.1 (1.405 ± 0.081) | 66.9 (1.378 ± 0.035) | 94.8 (1.146 ± 0.032) | 3506.2 (0.943 ± 0.027) |
| 4/6/3/3 (x 150 µm, y 37.5 µm) | 106.5 (1.685 ± 0.064) | 82.3 (2.044 ± 0.056) | 126.6 (1.421 ± 0.050) | 81.2 (1.997 ± 0.123) | 90.4 (1.862 ± 0.053) | 120.5 (1.457 ± 0.051) | 3610.2 (0.971 ± 0.026) |
| 4/7/2/3 (x 150 µm, y 18.75 µm) | 104.0 (1.646 ± 0.077) | 81.8 (2.033 ± 0.054) | 127.0 (1.425 ± 0.050) | 79.5 (1.957 ± 0.117) | 89.4 (1.843 ± 0.050) | 119.4 (1.443 ± 0.052) | 3525.0 (0.948 ± 0.027) |
| 5/7/2/2 (x 75 µm, y 18.75 µm) | 81.2 (1.284 ± 0.047) | 59.3 (1.472 ± 0.036) | 103.2 (1.159 ± 0.031) | 58.8 (1.448 ± 0.090) | 65.8 (1.356 ± 0.033) | 96.6 (1.168 ± 0.031) | 3492.2 (0.939 ± 0.025) |
| 6/7/0/3 (x 37.5 µm, y 18.75 µm) | 69.2 (1.094 ± 0.042) | 47.9 (1.189 ± 0.032) | 94.9 (1.065 ± 0.026) | 47.5 (1.170 ± 0.062) | 56.8 (1.170 ± 0.023) | 87.4 (1.057 ± 0.029) | 3542.7 (0.953 ± 0.027) |
| bending-angle only 6/6/0/4, sub-area | 72.2 (1.143 ± 0.042) | 47.7 (1.186 ± 0.028) | 94.9 (1.065 ± 0.028) | 45.7 (1.124 ± 0.055) | 56.7 (1.168 ± 0.024) | 88.0 (1.064 ± 0.028) | 3544.2 (0.953 ± 0.028) |
| 7/7/0/2 (x 18.75 µm, y 18.75 µm) | 64.9 (1.028 ± 0.028) | 44.7 (1.112 ± 0.024) | 96.6 (1.084 ± 0.027) | 43.3 (1.065 ± 0.047) | 52.9 (1.090 ± 0.020) | 87.2 (1.054 ± 0.028) | 3512.6 (0.945 ± 0.024) |
| 8/8/0/0 (x 9.375 µm, y 9.375 µm) | 67.5 (1.067 ± 0.025) | 43.0 (1.069 ± 0.020) | 92.1 (1.034 ± 0.022) | 41.3 (1.016 ± 0.048) | 51.7 (1.065 ± 0.017) | 84.9 (1.026 ± 0.021) | 3444.3 (0.926 ± 0.023) |
| x F / y F / alpha F / beta F, all clusters sent | 61.8 (0.978 ± 0.019) | 39.7 (0.986 ± 0.014) | 87.5 (0.982 ± 0.020) | 39.9 (0.983 ± 0.041) | 47.9 (0.988 ± 0.013) | 80.6 (0.974 ± 0.018) | 3772.5 (1.015 ± 0.025) |
| 4/4/4/4 (x 150 µm, y 150 µm), all clusters sent | 101.5 (1.606 ± 0.074) | 78.7 (1.955 ± 0.049) | 121.6 (1.365 ± 0.049) | 79.2 (1.948 ± 0.130) | 84.9 (1.749 ± 0.043) | 114.5 (1.384 ± 0.048) | 3813.9 (1.026 ± 0.028) |

#### AAAI: secondary: separation of b/c-daughter tracks from prompt tracks (area under the curve), and prompt tails

Differences are to "unquantized, no cluster limit" with the paired bootstrap sd. The |d0| separation saturates on long-lived daughters, so it is also given for daughters with true |d0| < 200 µm.

| quantization scenario | by \|d0\| | by \|d0\|/σ(d0) | by \|d0\|, true \|d0\| < 200 µm | by \|d0\|/σ(d0), true \|d0\| < 200 µm | prompt share with \|d0 − true\| > 100 µm |
|---|---|---|---|---|---|
| unquantized, no cluster limit | 0.7894 (+0.0000 ± 0.0000) | 0.8641 (+0.0000 ± 0.0000) | 0.6934 (+0.0000 ± 0.0000) | 0.7972 (+0.0000 ± 0.0000) | 0.0929 ± 0.0012 |
| unquantized, no cluster limit, size-blind | 0.7869 (-0.0024 ± 0.0011) | 0.8630 (-0.0011 ± 0.0014) | 0.6897 (-0.0037 ± 0.0018) | 0.7951 (-0.0021 ± 0.0022) | 0.0978 ± 0.0012 |
| unquantized, no cluster limit, new angle table | 0.7894 (+0.0001 ± 0.0007) | 0.8636 (-0.0005 ± 0.0007) | 0.6935 (+0.0001 ± 0.0010) | 0.7963 (-0.0009 ± 0.0010) | 0.0932 ± 0.0011 |
| network, float | 0.7876 (-0.0018 ± 0.0017) | 0.8568 (-0.0073 ± 0.0021) | 0.6921 (-0.0013 ± 0.0027) | 0.7876 (-0.0097 ± 0.0033) | 0.1002 ± 0.0012 |
| 4/4/4/4, sub-area | 0.7309 (-0.0585 ± 0.0039) | 0.7665 (-0.0976 ± 0.0045) | 0.6028 (-0.0906 ± 0.0062) | 0.6522 (-0.1450 ± 0.0069) | 0.2167 ± 0.0016 |
| 4/4/4/4, whole sensor | 0.6334 (-0.1560 ± 0.0052) | 0.6712 (-0.1929 ± 0.0056) | 0.4958 (-0.1976 ± 0.0077) | 0.5437 (-0.2535 ± 0.0079) | 0.5833 ± 0.0019 |
| bending-angle only 6/6/0/4, sub-area | 0.7779 (-0.0115 ± 0.0028) | 0.8253 (-0.0388 ± 0.0034) | 0.6771 (-0.0163 ± 0.0045) | 0.7405 (-0.0567 ± 0.0053) | 0.1082 ± 0.0012 |
| bending-angle only 6/6/0/4, whole sensor | 0.7288 (-0.0606 ± 0.0039) | 0.7639 (-0.1002 ± 0.0045) | 0.6001 (-0.0933 ± 0.0062) | 0.6486 (-0.1486 ± 0.0068) | 0.2206 ± 0.0015 |
| bending-angle only, float (F/F/0/F) | 0.7862 (-0.0032 ± 0.0017) | 0.8552 (-0.0089 ± 0.0021) | 0.6909 (-0.0025 ± 0.0025) | 0.7860 (-0.0112 ± 0.0032) | 0.1026 ± 0.0012 |
| positions only, float (F/F/0/0) | 0.7828 (-0.0066 ± 0.0016) | 0.8528 (-0.0113 ± 0.0020) | 0.6867 (-0.0067 ± 0.0024) | 0.7821 (-0.0151 ± 0.0031) | 0.1064 ± 0.0012 |
| 5/5/3/3 (x 75 µm, y 75 µm) | 0.7584 (-0.0310 ± 0.0037) | 0.7975 (-0.0666 ± 0.0045) | 0.6453 (-0.0481 ± 0.0058) | 0.6980 (-0.0992 ± 0.0068) | 0.1293 ± 0.0014 |
| 6/6/2/2 (x 37.5 µm, y 37.5 µm) | 0.7779 (-0.0115 ± 0.0029) | 0.8250 (-0.0391 ± 0.0034) | 0.6773 (-0.0161 ± 0.0045) | 0.7409 (-0.0563 ± 0.0053) | 0.1073 ± 0.0012 |
| 5/6/2/3 (x 75 µm, y 37.5 µm) | 0.7782 (-0.0112 ± 0.0029) | 0.8252 (-0.0389 ± 0.0034) | 0.6772 (-0.0162 ± 0.0046) | 0.7411 (-0.0561 ± 0.0053) | 0.1063 ± 0.0012 |
| 4/6/3/3 (x 150 µm, y 37.5 µm) | 0.7803 (-0.0091 ± 0.0029) | 0.8267 (-0.0374 ± 0.0035) | 0.6796 (-0.0138 ± 0.0046) | 0.7421 (-0.0551 ± 0.0054) | 0.1043 ± 0.0012 |
| 4/7/2/3 (x 150 µm, y 18.75 µm) | 0.7844 (-0.0050 ± 0.0024) | 0.8434 (-0.0208 ± 0.0030) | 0.6869 (-0.0065 ± 0.0036) | 0.7679 (-0.0293 ± 0.0046) | 0.1006 ± 0.0012 |
| 5/7/2/2 (x 75 µm, y 18.75 µm) | 0.7836 (-0.0058 ± 0.0023) | 0.8428 (-0.0213 ± 0.0029) | 0.6861 (-0.0073 ± 0.0036) | 0.7671 (-0.0302 ± 0.0044) | 0.1020 ± 0.0011 |
| 6/7/0/3 (x 37.5 µm, y 18.75 µm) | 0.7828 (-0.0065 ± 0.0023) | 0.8425 (-0.0216 ± 0.0029) | 0.6850 (-0.0084 ± 0.0035) | 0.7661 (-0.0311 ± 0.0045) | 0.1040 ± 0.0012 |
| bending-angle only 6/6/0/4, sub-area | 0.7779 (-0.0115 ± 0.0028) | 0.8253 (-0.0388 ± 0.0034) | 0.6771 (-0.0163 ± 0.0045) | 0.7405 (-0.0567 ± 0.0053) | 0.1082 ± 0.0012 |
| 7/7/0/2 (x 18.75 µm, y 18.75 µm) | 0.7804 (-0.0090 ± 0.0022) | 0.8407 (-0.0234 ± 0.0028) | 0.6819 (-0.0115 ± 0.0034) | 0.7634 (-0.0338 ± 0.0044) | 0.1056 ± 0.0012 |
| 8/8/0/0 (x 9.375 µm, y 9.375 µm) | 0.7805 (-0.0089 ± 0.0019) | 0.8467 (-0.0174 ± 0.0023) | 0.6828 (-0.0106 ± 0.0030) | 0.7726 (-0.0246 ± 0.0036) | 0.1064 ± 0.0012 |
| x F / y F / alpha F / beta F, all clusters sent | 0.7877 (-0.0016 ± 0.0015) | 0.8630 (-0.0011 ± 0.0017) | 0.6921 (-0.0013 ± 0.0023) | 0.7964 (-0.0008 ± 0.0027) | 0.0974 ± 0.0012 |
| 4/4/4/4 (x 150 µm, y 150 µm), all clusters sent | 0.7296 (-0.0598 ± 0.0039) | 0.7683 (-0.0959 ± 0.0046) | 0.6003 (-0.0931 ± 0.0061) | 0.6545 (-0.1428 ± 0.0069) | 0.2108 ± 0.0015 |

#### IAAA: the cap of three clusters per sub-area and the d0 of b/c daughters

Cap in this scan's quantization scenarios unless stated: three at random. d0 68 % half-width [µm] (ratio to "unquantized, no cluster limit" with 68 % band). "Forced" = the quantization scenario's measurements on the clusters "unquantized, no cluster limit" accepted (no hit choice, no cap).

| quantization scenario | b/c daughters, pT >= 5 GeV | b/c daughters, pT 2-5 GeV | prompt, all |
|---|---|---|---|
| unquantized, no cluster limit | 33.1 (1.000 [1.000, 1.000]; forced 1.000) | 69.3 (1.000 [1.000, 1.000]; forced 1.000) | 81.0 (1.000 [1.000, 1.000]; forced 1.000) |
| unquantized, no cluster limit, size-blind | 31.9 (0.963 [0.951, 0.989]; forced 0.982) | 70.7 (1.020 [0.999, 1.036]; forced 1.027) | 81.6 (1.007 [1.005, 1.008]; forced 1.009) |
| unquantized, no cluster limit, new angle table | 33.5 (1.013 [1.006, 1.027]; forced 0.999) | 70.7 (1.021 [1.001, 1.025]; forced 0.997) | 81.5 (1.006 [1.004, 1.008]; forced 1.000) |
| network, float | 32.7 (0.987 [0.974, 1.017]; forced 0.983) | 71.0 (1.024 [0.998, 1.043]; forced 1.031) | 81.7 (1.008 [1.005, 1.011]; forced 1.009) |
| x F / y F / alpha F / beta F, all clusters sent | 32.4 (0.979 [0.964, 1.004]; forced 0.983) | 70.2 (1.013 [0.986, 1.028]; forced 1.031) | 81.6 (1.007 [1.005, 1.010]; forced 1.009) |
| bending-angle only, float (F/F/0/F) | 33.0 (0.997 [0.981, 1.032]; forced 0.983) | 70.8 (1.022 [0.994, 1.038]; forced 1.031) | 81.8 (1.010 [1.007, 1.012]; forced 1.009) |
| x F / y F / alpha 0 / beta F, all clusters sent | 32.8 (0.989 [0.972, 1.021]; forced 0.983) | 70.1 (1.012 [0.983, 1.023]; forced 1.031) | 81.7 (1.008 [1.006, 1.011]; forced 1.009) |
| 4/4/4/4, sub-area | 78.9 (2.383 [2.332, 2.483]; forced 2.368) | 113.6 (1.640 [1.574, 1.712]; forced 1.600) | 128.8 (1.589 [1.580, 1.597]; forced 1.588) |
| 4/4/4/4 (x 150 µm, y 150 µm), all clusters sent | 78.9 (2.383 [2.334, 2.482]; forced 2.368) | 112.7 (1.626 [1.565, 1.703]; forced 1.600) | 128.7 (1.588 [1.579, 1.596]; forced 1.588) |
| bending-angle only 6/6/0/4, sub-area | 44.8 (1.353 [1.316, 1.398]; forced 1.351) | 72.0 (1.039 [1.007, 1.080]; forced 1.050) | 89.4 (1.103 [1.098, 1.108]; forced 1.108) |
| 6/6/0/4 (x 37.5 µm, y 37.5 µm), all clusters sent | 44.8 (1.353 [1.314, 1.398]; forced 1.351) | 71.2 (1.027 [0.995, 1.068]; forced 1.050) | 89.3 (1.102 [1.097, 1.107]; forced 1.108) |

- network, float, all clusters sent ÷ capped, b/c daughters, pT >= 5 GeV: 0.991 [0.982, 0.997] (-1.1 sd)
- network, float, all clusters sent ÷ capped, b/c daughters, pT 2-5 GeV: 0.989 [0.978, 0.996] (-1.2 sd)
- network, float, all clusters sent ÷ capped, prompt, all: 0.999 [0.999, 1.000] (-2.6 sd)
- bending-angle only, float (F/F/0/F), all clusters sent ÷ capped, b/c daughters, pT >= 5 GeV: 0.993 [0.982, 0.998] (-1.0 sd)
- bending-angle only, float (F/F/0/F), all clusters sent ÷ capped, b/c daughters, pT 2-5 GeV: 0.991 [0.978, 0.996] (-1.0 sd)
- bending-angle only, float (F/F/0/F), all clusters sent ÷ capped, prompt, all: 0.999 [0.999, 0.999] (-2.5 sd)
- 4/4/4/4, sub-area, all clusters sent ÷ capped, b/c daughters, pT >= 5 GeV: 1.000 [0.996, 1.004] (+0.0 sd)
- 4/4/4/4, sub-area, all clusters sent ÷ capped, b/c daughters, pT 2-5 GeV: 0.991 [0.991, 1.000] (-1.8 sd)
- 4/4/4/4, sub-area, all clusters sent ÷ capped, prompt, all: 0.999 [0.999, 1.000] (-1.9 sd)
- bending-angle only 6/6/0/4, sub-area, all clusters sent ÷ capped, b/c daughters, pT >= 5 GeV: 1.000 [0.996, 1.004] (+0.0 sd)
- bending-angle only 6/6/0/4, sub-area, all clusters sent ÷ capped, b/c daughters, pT 2-5 GeV: 0.989 [0.980, 0.997] (-1.3 sd)
- bending-angle only 6/6/0/4, sub-area, all clusters sent ÷ capped, prompt, all: 0.999 [0.999, 0.999] (-2.8 sd)

#### IAAA: b/c daughters and displaced tracks, d0 68 % half-width [µm] (ratio to "unquantized, no cluster limit" ± sd); |η| inclusive; per cell, not simultaneous

| quantization scenario | b/c daughters, pT 2-5 GeV (n = 1,380) | b/c daughters, pT >= 5 GeV (n = 2,153) | displaced inside IL1, pT 2-5 GeV (n = 2,586) | displaced inside IL1, pT >= 5 GeV (n = 317) | b/c daughters, all pT (n = 3,533) | displaced inside IL1, all pT (n = 2,903) | born beyond IL1, all pT (n = 4,577) |
|---|---|---|---|---|---|---|---|
| unquantized, no cluster limit | 69.3 (1.000 ± 0.000) | 33.1 (1.000 ± 0.000) | 89.1 (1.000 ± 0.000) | 34.9 (1.000 ± 0.000) | 45.9 (1.000 ± 0.000) | 83.7 (1.000 ± 0.000) | 1294.1 (1.000 ± 0.000) |
| unquantized, no cluster limit, size-blind | 70.7 (1.020 ± 0.019) | 31.9 (0.963 ± 0.019) | 89.5 (1.005 ± 0.009) | 34.1 (0.976 ± 0.039) | 46.2 (1.008 ± 0.015) | 84.3 (1.006 ± 0.009) | 1295.2 (1.001 ± 0.005) |
| unquantized, no cluster limit, new angle table | 70.7 (1.021 ± 0.012) | 33.5 (1.013 ± 0.010) | 88.1 (0.990 ± 0.009) | 35.2 (1.007 ± 0.023) | 46.5 (1.015 ± 0.009) | 83.4 (0.997 ± 0.008) | 1278.7 (0.988 ± 0.017) |
| network, float | 71.0 (1.024 ± 0.023) | 32.7 (0.987 ± 0.022) | 89.3 (1.002 ± 0.013) | 34.3 (0.981 ± 0.042) | 47.5 (1.037 ± 0.018) | 83.9 (1.002 ± 0.013) | 1276.9 (0.987 ± 0.023) |
| 4/4/4/4, sub-area | 113.6 (1.640 ± 0.069) | 78.9 (2.383 ± 0.075) | 134.4 (1.509 ± 0.044) | 86.4 (2.473 ± 0.165) | 92.3 (2.012 ± 0.055) | 129.0 (1.540 ± 0.042) | 1236.6 (0.956 ± 0.025) |
| 4/4/4/4, whole sensor | 235.4 (3.396 ± 0.158) | 177.5 (5.359 ± 0.191) | 274.9 (3.086 ± 0.092) | 200.9 (5.751 ± 0.447) | 201.3 (4.390 ± 0.137) | 264.3 (3.157 ± 0.096) | 1251.2 (0.967 ± 0.029) |
| bending-angle only 6/6/0/4, sub-area | 72.0 (1.039 ± 0.038) | 44.8 (1.353 ± 0.042) | 96.3 (1.082 ± 0.022) | 46.4 (1.328 ± 0.117) | 54.8 (1.195 ± 0.033) | 90.4 (1.080 ± 0.021) | 1238.0 (0.957 ± 0.025) |
| bending-angle only 6/6/0/4, whole sensor | 112.5 (1.623 ± 0.070) | 78.2 (2.362 ± 0.074) | 134.1 (1.506 ± 0.042) | 86.3 (2.472 ± 0.163) | 92.3 (2.012 ± 0.055) | 128.5 (1.535 ± 0.041) | 1189.9 (0.920 ± 0.026) |
| bending-angle only, float (F/F/0/F) | 70.8 (1.022 ± 0.022) | 33.0 (0.997 ± 0.025) | 89.3 (1.003 ± 0.013) | 34.7 (0.994 ± 0.047) | 47.2 (1.029 ± 0.019) | 84.5 (1.010 ± 0.013) | 1222.9 (0.945 ± 0.025) |
| positions only, float (F/F/0/0) | 70.8 (1.022 ± 0.022) | 32.5 (0.981 ± 0.023) | 88.7 (0.996 ± 0.012) | 34.4 (0.984 ± 0.045) | 46.7 (1.019 ± 0.018) | 84.0 (1.004 ± 0.013) | 1257.8 (0.972 ± 0.021) |
| 5/5/3/3 (x 75 µm, y 75 µm) | 84.1 (1.214 ± 0.052) | 55.6 (1.679 ± 0.054) | 107.7 (1.210 ± 0.031) | 60.9 (1.744 ± 0.143) | 66.4 (1.449 ± 0.039) | 103.0 (1.231 ± 0.030) | 1244.3 (0.962 ± 0.024) |
| 6/6/2/2 (x 37.5 µm, y 37.5 µm) | 72.9 (1.052 ± 0.039) | 44.7 (1.351 ± 0.042) | 96.8 (1.087 ± 0.022) | 47.8 (1.369 ± 0.118) | 55.4 (1.207 ± 0.033) | 90.7 (1.084 ± 0.022) | 1285.1 (0.993 ± 0.022) |
| 5/6/2/3 (x 75 µm, y 37.5 µm) | 72.1 (1.041 ± 0.041) | 44.2 (1.334 ± 0.043) | 96.8 (1.087 ± 0.025) | 47.5 (1.359 ± 0.112) | 54.9 (1.197 ± 0.033) | 90.4 (1.079 ± 0.022) | 1223.2 (0.945 ± 0.024) |
| 4/6/3/3 (x 150 µm, y 37.5 µm) | 73.3 (1.058 ± 0.040) | 44.7 (1.349 ± 0.043) | 98.3 (1.104 ± 0.022) | 47.0 (1.345 ± 0.106) | 54.9 (1.198 ± 0.033) | 91.8 (1.096 ± 0.023) | 1281.1 (0.990 ± 0.024) |
| 4/7/2/3 (x 150 µm, y 18.75 µm) | 71.3 (1.029 ± 0.029) | 38.4 (1.161 ± 0.033) | 92.5 (1.039 ± 0.021) | 38.7 (1.109 ± 0.080) | 49.8 (1.086 ± 0.024) | 87.6 (1.047 ± 0.018) | 1232.1 (0.952 ± 0.023) |
| 5/7/2/2 (x 75 µm, y 18.75 µm) | 70.5 (1.017 ± 0.030) | 37.7 (1.138 ± 0.033) | 91.9 (1.032 ± 0.022) | 40.0 (1.144 ± 0.077) | 50.1 (1.093 ± 0.023) | 87.1 (1.040 ± 0.018) | 1275.6 (0.986 ± 0.021) |
| 6/7/0/3 (x 37.5 µm, y 18.75 µm) | 70.3 (1.015 ± 0.029) | 38.9 (1.176 ± 0.036) | 91.9 (1.031 ± 0.021) | 39.0 (1.118 ± 0.088) | 50.4 (1.100 ± 0.023) | 86.9 (1.038 ± 0.018) | 1212.2 (0.937 ± 0.024) |
| bending-angle only 6/6/0/4, sub-area | 72.0 (1.039 ± 0.038) | 44.8 (1.353 ± 0.042) | 96.3 (1.082 ± 0.022) | 46.4 (1.328 ± 0.117) | 54.8 (1.195 ± 0.033) | 90.4 (1.080 ± 0.021) | 1238.0 (0.957 ± 0.025) |
| 7/7/0/2 (x 18.75 µm, y 18.75 µm) | 70.4 (1.016 ± 0.030) | 38.3 (1.157 ± 0.032) | 91.3 (1.025 ± 0.023) | 39.0 (1.117 ± 0.083) | 50.3 (1.098 ± 0.023) | 87.2 (1.041 ± 0.017) | 1261.9 (0.975 ± 0.023) |
| 8/8/0/0 (x 9.375 µm, y 9.375 µm) | 72.5 (1.046 ± 0.026) | 34.1 (1.030 ± 0.027) | 89.7 (1.007 ± 0.014) | 34.6 (0.991 ± 0.060) | 48.2 (1.051 ± 0.021) | 84.0 (1.003 ± 0.017) | 1253.5 (0.969 ± 0.021) |
| x F / y F / alpha F / beta F, all clusters sent | 70.2 (1.013 ± 0.022) | 32.4 (0.979 ± 0.021) | 89.1 (1.000 ± 0.013) | 34.3 (0.981 ± 0.042) | 46.7 (1.019 ± 0.017) | 83.8 (1.000 ± 0.013) | 1273.0 (0.984 ± 0.023) |
| 4/4/4/4 (x 150 µm, y 150 µm), all clusters sent | 112.7 (1.626 ± 0.069) | 78.9 (2.383 ± 0.075) | 134.5 (1.510 ± 0.043) | 86.4 (2.473 ± 0.165) | 91.7 (1.999 ± 0.055) | 129.1 (1.542 ± 0.042) | 1236.6 (0.956 ± 0.025) |

#### IAAA: b/c daughters and displaced tracks, z0 68 % half-width [µm] (ratio to "unquantized, no cluster limit" ± sd); |η| inclusive; per cell, not simultaneous

| quantization scenario | b/c daughters, pT 2-5 GeV (n = 1,380) | b/c daughters, pT >= 5 GeV (n = 2,153) | displaced inside IL1, pT 2-5 GeV (n = 2,586) | displaced inside IL1, pT >= 5 GeV (n = 317) | b/c daughters, all pT (n = 3,533) | displaced inside IL1, all pT (n = 2,903) | born beyond IL1, all pT (n = 4,577) |
|---|---|---|---|---|---|---|---|
| unquantized, no cluster limit | 121.8 (1.000 ± 0.000) | 69.9 (1.000 ± 0.000) | 192.3 (1.000 ± 0.000) | 64.3 (1.000 ± 0.000) | 89.0 (1.000 ± 0.000) | 176.1 (1.000 ± 0.000) | 3509.0 (1.000 ± 0.000) |
| unquantized, no cluster limit, size-blind | 120.3 (0.988 ± 0.016) | 69.5 (0.994 ± 0.013) | 192.6 (1.002 ± 0.010) | 65.6 (1.021 ± 0.034) | 89.6 (1.008 ± 0.010) | 179.7 (1.020 ± 0.011) | 3507.7 (1.000 ± 0.004) |
| unquantized, no cluster limit, new angle table | 124.4 (1.022 ± 0.014) | 70.3 (1.005 ± 0.008) | 192.4 (1.001 ± 0.015) | 64.1 (0.998 ± 0.026) | 89.5 (1.006 ± 0.008) | 177.7 (1.009 ± 0.015) | 3531.2 (1.006 ± 0.016) |
| network, float | 119.3 (0.980 ± 0.023) | 71.2 (1.018 ± 0.017) | 194.9 (1.014 ± 0.020) | 64.3 (1.000 ± 0.038) | 89.5 (1.006 ± 0.013) | 180.0 (1.022 ± 0.020) | 3457.4 (0.985 ± 0.022) |
| 4/4/4/4, sub-area | 174.2 (1.431 ± 0.062) | 123.6 (1.767 ± 0.060) | 234.8 (1.221 ± 0.045) | 124.5 (1.937 ± 0.161) | 138.7 (1.559 ± 0.045) | 221.8 (1.260 ± 0.044) | 3390.9 (0.966 ± 0.022) |
| 4/4/4/4, whole sensor | 317.5 (2.608 ± 0.132) | 278.5 (3.981 ± 0.133) | 418.2 (2.175 ± 0.088) | 264.3 (4.112 ± 0.375) | 291.8 (3.279 ± 0.107) | 399.4 (2.268 ± 0.086) | 3534.3 (1.007 ± 0.030) |
| bending-angle only 6/6/0/4, sub-area | 128.5 (1.056 ± 0.033) | 77.7 (1.110 ± 0.030) | 197.6 (1.028 ± 0.026) | 68.3 (1.063 ± 0.067) | 96.3 (1.082 ± 0.024) | 180.0 (1.022 ± 0.027) | 3295.2 (0.939 ± 0.024) |
| bending-angle only 6/6/0/4, whole sensor | 175.3 (1.440 ± 0.061) | 124.9 (1.786 ± 0.060) | 234.3 (1.219 ± 0.045) | 123.6 (1.923 ± 0.160) | 141.1 (1.586 ± 0.046) | 220.7 (1.254 ± 0.045) | 3235.5 (0.922 ± 0.023) |
| bending-angle only, float (F/F/0/F) | 119.4 (0.981 ± 0.021) | 71.6 (1.024 ± 0.018) | 195.1 (1.015 ± 0.020) | 63.6 (0.989 ± 0.040) | 90.0 (1.011 ± 0.013) | 180.9 (1.027 ± 0.020) | 3337.1 (0.951 ± 0.024) |
| positions only, float (F/F/0/0) | 121.3 (0.996 ± 0.022) | 71.9 (1.027 ± 0.018) | 192.1 (0.999 ± 0.019) | 65.6 (1.021 ± 0.041) | 90.8 (1.021 ± 0.014) | 178.9 (1.016 ± 0.018) | 3358.2 (0.957 ± 0.022) |
| 5/5/3/3 (x 75 µm, y 75 µm) | 144.6 (1.187 ± 0.046) | 91.9 (1.315 ± 0.042) | 222.0 (1.155 ± 0.038) | 83.9 (1.306 ± 0.102) | 110.9 (1.247 ± 0.032) | 198.2 (1.125 ± 0.037) | 3488.9 (0.994 ± 0.023) |
| 6/6/2/2 (x 37.5 µm, y 37.5 µm) | 129.9 (1.067 ± 0.034) | 77.2 (1.104 ± 0.030) | 197.5 (1.027 ± 0.026) | 68.3 (1.062 ± 0.068) | 96.3 (1.083 ± 0.023) | 180.0 (1.022 ± 0.027) | 3365.1 (0.959 ± 0.024) |
| 5/6/2/3 (x 75 µm, y 37.5 µm) | 140.2 (1.152 ± 0.038) | 92.3 (1.320 ± 0.044) | 215.9 (1.123 ± 0.038) | 86.9 (1.353 ± 0.103) | 110.6 (1.243 ± 0.032) | 196.2 (1.114 ± 0.035) | 3372.8 (0.961 ± 0.024) |
| 4/6/3/3 (x 150 µm, y 37.5 µm) | 175.4 (1.441 ± 0.062) | 123.1 (1.760 ± 0.060) | 234.1 (1.217 ± 0.045) | 121.8 (1.895 ± 0.151) | 140.3 (1.577 ± 0.045) | 217.9 (1.238 ± 0.043) | 3388.8 (0.966 ± 0.024) |
| 4/7/2/3 (x 150 µm, y 18.75 µm) | 177.0 (1.454 ± 0.063) | 123.9 (1.771 ± 0.060) | 236.9 (1.232 ± 0.044) | 122.2 (1.901 ± 0.168) | 140.2 (1.575 ± 0.046) | 218.6 (1.242 ± 0.041) | 3301.0 (0.941 ± 0.023) |
| 5/7/2/2 (x 75 µm, y 18.75 µm) | 139.9 (1.149 ± 0.039) | 93.1 (1.331 ± 0.042) | 213.3 (1.109 ± 0.034) | 86.9 (1.351 ± 0.104) | 111.1 (1.249 ± 0.032) | 197.7 (1.123 ± 0.031) | 3364.6 (0.959 ± 0.024) |
| 6/7/0/3 (x 37.5 µm, y 18.75 µm) | 129.2 (1.061 ± 0.034) | 77.9 (1.113 ± 0.028) | 197.8 (1.029 ± 0.026) | 68.5 (1.066 ± 0.075) | 97.1 (1.091 ± 0.022) | 183.2 (1.040 ± 0.025) | 3323.6 (0.947 ± 0.026) |
| bending-angle only 6/6/0/4, sub-area | 128.5 (1.056 ± 0.033) | 77.7 (1.110 ± 0.030) | 197.6 (1.028 ± 0.026) | 68.3 (1.063 ± 0.067) | 96.3 (1.082 ± 0.024) | 180.0 (1.022 ± 0.027) | 3295.2 (0.939 ± 0.024) |
| 7/7/0/2 (x 18.75 µm, y 18.75 µm) | 128.1 (1.052 ± 0.028) | 74.5 (1.065 ± 0.024) | 193.9 (1.008 ± 0.022) | 66.5 (1.035 ± 0.063) | 93.7 (1.053 ± 0.019) | 179.1 (1.017 ± 0.025) | 3370.7 (0.961 ± 0.023) |
| 8/8/0/0 (x 9.375 µm, y 9.375 µm) | 124.3 (1.021 ± 0.023) | 72.2 (1.033 ± 0.022) | 190.8 (0.992 ± 0.021) | 70.4 (1.095 ± 0.060) | 90.7 (1.020 ± 0.016) | 176.2 (1.000 ± 0.018) | 3330.5 (0.949 ± 0.022) |
| x F / y F / alpha F / beta F, all clusters sent | 119.1 (0.978 ± 0.022) | 69.6 (0.995 ± 0.015) | 194.9 (1.014 ± 0.020) | 64.3 (1.000 ± 0.038) | 88.7 (0.997 ± 0.012) | 180.0 (1.022 ± 0.020) | 3420.5 (0.975 ± 0.022) |
| 4/4/4/4 (x 150 µm, y 150 µm), all clusters sent | 173.1 (1.422 ± 0.063) | 122.1 (1.745 ± 0.060) | 234.7 (1.221 ± 0.045) | 124.5 (1.937 ± 0.161) | 137.4 (1.545 ± 0.046) | 221.7 (1.259 ± 0.044) | 3381.3 (0.964 ± 0.022) |

#### IAAA: secondary: separation of b/c-daughter tracks from prompt tracks (area under the curve), and prompt tails

Differences are to "unquantized, no cluster limit" with the paired bootstrap sd. The |d0| separation saturates on long-lived daughters, so it is also given for daughters with true |d0| < 200 µm.

| quantization scenario | by \|d0\| | by \|d0\|/σ(d0) | by \|d0\|, true \|d0\| < 200 µm | by \|d0\|/σ(d0), true \|d0\| < 200 µm | prompt share with \|d0 − true\| > 100 µm |
|---|---|---|---|---|---|
| unquantized, no cluster limit | 0.7069 (+0.0000 ± 0.0000) | 0.7953 (+0.0000 ± 0.0000) | 0.5685 (+0.0000 ± 0.0000) | 0.6936 (+0.0000 ± 0.0000) | 0.2514 ± 0.0017 |
| unquantized, no cluster limit, size-blind | 0.7052 (-0.0017 ± 0.0011) | 0.7923 (-0.0031 ± 0.0019) | 0.5666 (-0.0018 ± 0.0017) | 0.6888 (-0.0048 ± 0.0029) | 0.2542 ± 0.0017 |
| unquantized, no cluster limit, new angle table | 0.7058 (-0.0011 ± 0.0007) | 0.7937 (-0.0017 ± 0.0008) | 0.5673 (-0.0011 ± 0.0010) | 0.6913 (-0.0022 ± 0.0011) | 0.2539 ± 0.0017 |
| network, float | 0.7058 (-0.0011 ± 0.0016) | 0.7909 (-0.0044 ± 0.0022) | 0.5683 (-0.0002 ± 0.0024) | 0.6875 (-0.0061 ± 0.0034) | 0.2552 ± 0.0017 |
| 4/4/4/4, sub-area | 0.6605 (-0.0464 ± 0.0043) | 0.7207 (-0.0747 ± 0.0050) | 0.5113 (-0.0572 ± 0.0065) | 0.5935 (-0.1001 ± 0.0075) | 0.4261 ± 0.0020 |
| 4/4/4/4, whole sensor | 0.5797 (-0.1272 ± 0.0055) | 0.6414 (-0.1540 ± 0.0061) | 0.4470 (-0.1214 ± 0.0076) | 0.5198 (-0.1737 ± 0.0088) | 0.6863 ± 0.0018 |
| bending-angle only 6/6/0/4, sub-area | 0.7022 (-0.0047 ± 0.0029) | 0.7725 (-0.0229 ± 0.0038) | 0.5656 (-0.0029 ± 0.0044) | 0.6630 (-0.0306 ± 0.0057) | 0.2807 ± 0.0017 |
| bending-angle only 6/6/0/4, whole sensor | 0.6600 (-0.0469 ± 0.0042) | 0.7202 (-0.0752 ± 0.0050) | 0.5115 (-0.0570 ± 0.0064) | 0.5936 (-0.1000 ± 0.0074) | 0.4280 ± 0.0020 |
| bending-angle only, float (F/F/0/F) | 0.7044 (-0.0025 ± 0.0016) | 0.7904 (-0.0050 ± 0.0022) | 0.5671 (-0.0014 ± 0.0024) | 0.6871 (-0.0065 ± 0.0034) | 0.2561 ± 0.0017 |
| positions only, float (F/F/0/0) | 0.7017 (-0.0052 ± 0.0015) | 0.7879 (-0.0074 ± 0.0022) | 0.5642 (-0.0042 ± 0.0023) | 0.6841 (-0.0095 ± 0.0033) | 0.2580 ± 0.0018 |
| 5/5/3/3 (x 75 µm, y 75 µm) | 0.6850 (-0.0219 ± 0.0033) | 0.7476 (-0.0477 ± 0.0040) | 0.5390 (-0.0295 ± 0.0051) | 0.6260 (-0.0676 ± 0.0061) | 0.3304 ± 0.0019 |
| 6/6/2/2 (x 37.5 µm, y 37.5 µm) | 0.7007 (-0.0062 ± 0.0027) | 0.7713 (-0.0241 ± 0.0037) | 0.5635 (-0.0049 ± 0.0042) | 0.6619 (-0.0316 ± 0.0056) | 0.2819 ± 0.0018 |
| 5/6/2/3 (x 75 µm, y 37.5 µm) | 0.7006 (-0.0063 ± 0.0028) | 0.7712 (-0.0241 ± 0.0037) | 0.5626 (-0.0059 ± 0.0044) | 0.6612 (-0.0323 ± 0.0057) | 0.2812 ± 0.0017 |
| 4/6/3/3 (x 150 µm, y 37.5 µm) | 0.7038 (-0.0031 ± 0.0028) | 0.7745 (-0.0209 ± 0.0036) | 0.5667 (-0.0017 ± 0.0044) | 0.6651 (-0.0284 ± 0.0055) | 0.2802 ± 0.0018 |
| 4/7/2/3 (x 150 µm, y 18.75 µm) | 0.7056 (-0.0013 ± 0.0022) | 0.7836 (-0.0117 ± 0.0031) | 0.5691 (+0.0007 ± 0.0034) | 0.6783 (-0.0152 ± 0.0047) | 0.2619 ± 0.0017 |
| 5/7/2/2 (x 75 µm, y 18.75 µm) | 0.7036 (-0.0033 ± 0.0021) | 0.7818 (-0.0136 ± 0.0030) | 0.5667 (-0.0018 ± 0.0033) | 0.6761 (-0.0175 ± 0.0046) | 0.2632 ± 0.0017 |
| 6/7/0/3 (x 37.5 µm, y 18.75 µm) | 0.7042 (-0.0027 ± 0.0022) | 0.7826 (-0.0128 ± 0.0030) | 0.5675 (-0.0009 ± 0.0034) | 0.6766 (-0.0170 ± 0.0046) | 0.2627 ± 0.0017 |
| bending-angle only 6/6/0/4, sub-area | 0.7022 (-0.0047 ± 0.0029) | 0.7725 (-0.0229 ± 0.0038) | 0.5656 (-0.0029 ± 0.0044) | 0.6630 (-0.0306 ± 0.0057) | 0.2807 ± 0.0017 |
| 7/7/0/2 (x 18.75 µm, y 18.75 µm) | 0.7043 (-0.0026 ± 0.0022) | 0.7825 (-0.0129 ± 0.0030) | 0.5682 (-0.0002 ± 0.0033) | 0.6767 (-0.0169 ± 0.0046) | 0.2642 ± 0.0017 |
| 8/8/0/0 (x 9.375 µm, y 9.375 µm) | 0.7025 (-0.0044 ± 0.0017) | 0.7857 (-0.0096 ± 0.0025) | 0.5659 (-0.0025 ± 0.0026) | 0.6814 (-0.0122 ± 0.0038) | 0.2607 ± 0.0018 |
| x F / y F / alpha F / beta F, all clusters sent | 0.7058 (-0.0011 ± 0.0015) | 0.7923 (-0.0030 ± 0.0021) | 0.5681 (-0.0004 ± 0.0024) | 0.6893 (-0.0042 ± 0.0032) | 0.2549 ± 0.0017 |
| 4/4/4/4 (x 150 µm, y 150 µm), all clusters sent | 0.6601 (-0.0468 ± 0.0043) | 0.7211 (-0.0743 ± 0.0050) | 0.5105 (-0.0580 ± 0.0065) | 0.5938 (-0.0997 ± 0.0075) | 0.4257 ± 0.0020 |

## 7. Near full resolution


Single-hit resolution of today's positions on barrel layer 1 (prompt, p ≥ 40 GeV, 568 clusters, AAAA): core RMS 4.1 µm in y, 16.7 µm in x (68 % half-widths 3.7 / 14.9 µm). Network: sensor term 2.0 µm (y) / 7.6 µm (x) in place of today's 3.1 / 12.3 µm.

Measured = "network, float" on today's positions (an upper bound). Model: form A = straight line of width² against single-hit variance through the fine-step points, read at the network's variance; form B = measured width × the forced refit's covariance ratio with position errors scaled to the network. The direct point above 50 GeV was not run.

#### AAAA: d0 against the y resolution

Points of the straight line: network_float, down_y_7b, down_y_8b, down_y_9b, down_y_10b. Below the 98 % same-clusters rule: down_y_7b (same clusters as network, float: 0.941); down_y_8b (same clusters as network, float: 0.965).

| cell | measured upper bound [µm] | form A, straight line [µm] | form B, covariance forecast [µm] | reading by the plan's rule | bits needed at the network's base, model (form A / form B denominators; sub-area bits) |
|---|---|---|---|---|---|
| prompt, all | 35.6 ± 0.2 | 35.2 ± 0.2 | 34.8 ± 0.2 | interval only: 34.8 um (covariance forecast) to 35.6 um (measured stand-in); straight line, informational only: 35.2 um; fewer than 3 fine-step points with >= 98 % of tracks on unchanged clusters (2 of 4 scanned) | 7 (median 7) / 7 (median 7) |
| prompt, |eta| 0-1.1, pT 2-5 GeV | 27.3 ± 0.2 | 26.9 ± 0.2 | 26.5 ± 0.2 | interval only: 26.5 um (covariance forecast) to 27.3 um (measured stand-in); straight line, informational only: 26.9 um; fewer than 3 fine-step points with >= 98 % of tracks on unchanged clusters (2 of 4 scanned); significant curvature (-2.4 sd) | 8 (median 7) / 8 (median 8) |
| prompt, |eta| 0-1.1, pT >= 5 GeV | 13.7 ± 0.3 | 13.0 ± 0.3 | 12.0 ± 0.3 | interval only: 12.0 um (covariance forecast) to 13.7 um (measured stand-in); straight line, informational only: 13.0 um; fewer than 3 fine-step points with >= 98 % of tracks on unchanged clusters (2 of 4 scanned) | 9 (median 8) / 10 (median 10) |
| prompt, |eta| 1.1-1.8, pT 2-5 GeV | 41.7 ± 0.4 | 41.2 ± 0.4 | 40.9 ± 0.4 | interval only: 40.9 um (covariance forecast) to 41.7 um (measured stand-in); straight line, informational only: 41.2 um; fewer than 3 fine-step points with >= 98 % of tracks on unchanged clusters (2 of 4 scanned) | 7 (median 7) / 7 (median 7) |
| prompt, |eta| 1.1-1.8, pT >= 5 GeV | 19.0 ± 0.6 | 18.3 ± 0.7 | 17.1 ± 0.5 | interval only: 17.1 um (covariance forecast) to 19.0 um (measured stand-in); straight line, informational only: 18.3 um; fewer than 3 fine-step points with >= 98 % of tracks on unchanged clusters (2 of 4 scanned) | 8 (median 8) / 9 (median 9) |
| prompt, |eta| 1.8-2.4, pT 2-5 GeV | 58.1 ± 0.7 | 57.8 ± 0.7 | 57.2 ± 0.7 | interval only: 57.2 um (covariance forecast) to 58.1 um (measured stand-in); straight line, informational only: 57.8 um; fewer than 3 fine-step points with >= 98 % of tracks on unchanged clusters (2 of 4 scanned) | 7 (median 7) / 7 (median 7) |
| prompt, |eta| 1.8-2.4, pT >= 5 GeV | 26.9 ± 1.4 | 26.7 ± 1.3 | 25.0 ± 1.3 | no measurable sensitivity to the y step: network value = measured 26.9 um; fewer than 3 fine-step points with >= 98 % of tracks on unchanged clusters (2 of 4 scanned) | 8 (median 7) / 9 (median 8) |
| prompt, |eta| 1.1-2.4, pT 2-5 GeV | 48.7 ± 0.4 | 48.3 ± 0.4 | 47.9 ± 0.4 | interval only: 47.9 um (covariance forecast) to 48.7 um (measured stand-in); straight line, informational only: 48.3 um; fewer than 3 fine-step points with >= 98 % of tracks on unchanged clusters (2 of 4 scanned); significant curvature (-2.3 sd) | 7 (median 7) / 7 (median 7) |
| prompt, |eta| 1.1-2.4, pT >= 5 GeV | 21.8 ± 0.7 | 21.1 ± 0.7 | 19.9 ± 0.7 | interval only: 19.9 um (covariance forecast) to 21.8 um (measured stand-in); straight line, informational only: 21.1 um; fewer than 3 fine-step points with >= 98 % of tracks on unchanged clusters (2 of 4 scanned) | 8 (median 8) / 9 (median 9) |

#### AAAA: z0 against the x resolution

Points of the straight line: network_float, down_x_5b, down_x_6b, down_x_7b, down_x_8b. Below the 98 % same-clusters rule: down_x_5b (same clusters as network, float: 0.912); down_x_6b (same clusters as network, float: 0.946); down_x_7b (same clusters as network, float: 0.970).

| cell | measured upper bound [µm] | form A, straight line [µm] | form B, covariance forecast [µm] | reading by the plan's rule | bits needed at the network's base, model (form A / form B denominators; sub-area bits) |
|---|---|---|---|---|---|
| prompt, all | 84.1 ± 0.7 | 81.9 ± 0.7 | 77.7 ± 0.7 | interval only: 77.7 um (covariance forecast) to 84.1 um (measured stand-in); straight line, informational only: 81.9 um; fewer than 3 fine-step points with >= 98 % of tracks on unchanged clusters (1 of 4 scanned) | 6 (median 6) / 6 (median 6) |
| prompt, |eta| 0-1.1, pT 2-5 GeV | 44.6 ± 0.3 | 42.3 ± 0.3 | 38.4 ± 0.2 | interval only: 38.4 um (covariance forecast) to 44.6 um (measured stand-in); straight line, informational only: 42.3 um; fewer than 3 fine-step points with >= 98 % of tracks on unchanged clusters (1 of 4 scanned); significant curvature (-2.3 sd) | 6 (median 6) / more than 8 (median more than 8) |
| prompt, |eta| 0-1.1, pT >= 5 GeV | 27.4 ± 0.5 | 24.4 ± 0.6 | 20.7 ± 0.4 | interval only: 20.7 um (covariance forecast) to 27.4 um (measured stand-in); straight line, informational only: 24.4 um; fewer than 3 fine-step points with >= 98 % of tracks on unchanged clusters (1 of 4 scanned) | 7 (median 7) / more than 8 (median more than 8) |
| prompt, |eta| 1.1-1.8, pT 2-5 GeV | 102.0 ± 1.1 | 100.1 ± 1.1 | 97.6 ± 1.0 | interval only: 97.6 um (covariance forecast) to 102.0 um (measured stand-in); straight line, informational only: 100.1 um; fewer than 3 fine-step points with >= 98 % of tracks on unchanged clusters (1 of 4 scanned) | 6 (median 5) / 6 (median 6) |
| prompt, |eta| 1.1-1.8, pT >= 5 GeV | 46.1 ± 1.9 | 42.1 ± 2.1 | 39.5 ± 1.7 | interval only: 39.5 um (covariance forecast) to 46.1 um (measured stand-in); straight line, informational only: 42.1 um; fewer than 3 fine-step points with >= 98 % of tracks on unchanged clusters (1 of 4 scanned) | 7 (median 7) / more than 8 (median 8) |
| prompt, |eta| 1.8-2.4, pT 2-5 GeV | 252.5 ± 3.0 | 251.3 ± 3.0 | 245.6 ± 2.9 | interval only: 245.6 um (covariance forecast) to 252.5 um (measured stand-in); straight line, informational only: 251.3 um; fewer than 3 fine-step points with >= 98 % of tracks on unchanged clusters (1 of 4 scanned) | 5 (median 5) / 5 (median 5) |
| prompt, |eta| 1.8-2.4, pT >= 5 GeV | 117.8 ± 5.9 | 117.9 ± 5.8 | 108.7 ± 5.5 | no measurable sensitivity to the x step: network value = measured 117.8 um; fewer than 3 fine-step points with >= 98 % of tracks on unchanged clusters (1 of 4 scanned) | 6 (median 5) / more than 8 (median 7) |
| prompt, |eta| 1.1-2.4, pT 2-5 GeV | 163.8 ± 1.6 | 162.4 ± 1.6 | 158.1 ± 1.5 | interval only: 158.1 um (covariance forecast) to 163.8 um (measured stand-in); straight line, informational only: 162.4 um; fewer than 3 fine-step points with >= 98 % of tracks on unchanged clusters (1 of 4 scanned) | 5 (median 5) / 5 (median 5) |
| prompt, |eta| 1.1-2.4, pT >= 5 GeV | 68.2 ± 2.2 | 64.7 ± 2.4 | 59.7 ± 1.9 | interval only: 59.7 um (covariance forecast) to 68.2 um (measured stand-in); straight line, informational only: 64.7 um; fewer than 3 fine-step points with >= 98 % of tracks on unchanged clusters (1 of 4 scanned) | 6 (median 6) / more than 8 (median 8) |

AAAA, bending-angle only, float: covariance forecast d0 34.8 ± 0.2 µm (measured 35.6 ± 0.2), z0 78.0 ± 0.7 µm (measured 84.4 ± 0.8).

#### AAAI: d0 against the y resolution

Points of the straight line: network_float, down_y_7b, down_y_8b, down_y_9b, down_y_10b. Below the 98 % same-clusters rule: down_y_7b (same clusters as network, float: 0.950); down_y_8b (same clusters as network, float: 0.972).

| cell | measured upper bound [µm] | form A, straight line [µm] | form B, covariance forecast [µm] | reading by the plan's rule | bits needed at the network's base, model (form A / form B denominators; sub-area bits) |
|---|---|---|---|---|---|
| prompt, all | 35.7 ± 0.2 | 35.3 ± 0.2 | 34.8 ± 0.2 | interval only: 34.8 um (covariance forecast) to 35.7 um (measured stand-in); straight line, informational only: 35.3 um; fewer than 3 fine-step points with >= 98 % of tracks on unchanged clusters (2 of 4 scanned) | 7 (median 7) / 7 (median 7) |
| prompt, |eta| 0-1.1, pT 2-5 GeV | 27.2 ± 0.2 | 26.8 ± 0.2 | 26.4 ± 0.2 | interval only: 26.4 um (covariance forecast) to 27.2 um (measured stand-in); straight line, informational only: 26.8 um; fewer than 3 fine-step points with >= 98 % of tracks on unchanged clusters (2 of 4 scanned) | 7 (median 7) / 8 (median 8) |
| prompt, |eta| 0-1.1, pT >= 5 GeV | 13.7 ± 0.3 | 13.0 ± 0.3 | 12.1 ± 0.3 | interval only: 12.1 um (covariance forecast) to 13.7 um (measured stand-in); straight line, informational only: 13.0 um; fewer than 3 fine-step points with >= 98 % of tracks on unchanged clusters (2 of 4 scanned) | 9 (median 8) / 10 (median 10) |
| prompt, |eta| 1.1-1.8, pT 2-5 GeV | 41.3 ± 0.4 | 40.8 ± 0.4 | 40.5 ± 0.4 | interval only: 40.5 um (covariance forecast) to 41.3 um (measured stand-in); straight line, informational only: 40.8 um; fewer than 3 fine-step points with >= 98 % of tracks on unchanged clusters (2 of 4 scanned) | 7 (median 7) / 7 (median 7) |
| prompt, |eta| 1.1-1.8, pT >= 5 GeV | 18.8 ± 0.6 | 18.0 ± 0.6 | 16.9 ± 0.5 | interval only: 16.9 um (covariance forecast) to 18.8 um (measured stand-in); straight line, informational only: 18.0 um; fewer than 3 fine-step points with >= 98 % of tracks on unchanged clusters (2 of 4 scanned) | 8 (median 8) / 9 (median 9) |
| prompt, |eta| 1.8-2.4, pT 2-5 GeV | 60.6 ± 0.6 | 60.3 ± 0.6 | 59.7 ± 0.6 | interval only: 59.7 um (covariance forecast) to 60.6 um (measured stand-in); straight line, informational only: 60.3 um; fewer than 3 fine-step points with >= 98 % of tracks on unchanged clusters (2 of 4 scanned) | 7 (median 7) / 7 (median 7) |
| prompt, |eta| 1.8-2.4, pT >= 5 GeV | 26.8 ± 1.4 | 25.7 ± 1.4 | 24.9 ± 1.3 | interval only: 24.9 um (covariance forecast) to 26.8 um (measured stand-in); straight line, informational only: 25.7 um; fewer than 3 fine-step points with >= 98 % of tracks on unchanged clusters (2 of 4 scanned) | 8 (median 8) / 9 (median 8) |
| prompt, |eta| 1.1-2.4, pT 2-5 GeV | 49.3 ± 0.4 | 49.0 ± 0.4 | 48.5 ± 0.4 | interval only: 48.5 um (covariance forecast) to 49.3 um (measured stand-in); straight line, informational only: 49.0 um; fewer than 3 fine-step points with >= 98 % of tracks on unchanged clusters (2 of 4 scanned) | 7 (median 7) / 7 (median 7) |
| prompt, |eta| 1.1-2.4, pT >= 5 GeV | 21.6 ± 0.6 | 20.6 ± 0.7 | 19.7 ± 0.6 | interval only: 19.7 um (covariance forecast) to 21.6 um (measured stand-in); straight line, informational only: 20.6 um; fewer than 3 fine-step points with >= 98 % of tracks on unchanged clusters (2 of 4 scanned) | 8 (median 8) / 9 (median 9) |

#### AAAI: z0 against the x resolution

Points of the straight line: network_float, down_x_5b, down_x_6b, down_x_7b, down_x_8b. Below the 98 % same-clusters rule: down_x_5b (same clusters as network, float: 0.921); down_x_6b (same clusters as network, float: 0.953); down_x_7b (same clusters as network, float: 0.974).

| cell | measured upper bound [µm] | form A, straight line [µm] | form B, covariance forecast [µm] | reading by the plan's rule | bits needed at the network's base, model (form A / form B denominators; sub-area bits) |
|---|---|---|---|---|---|
| prompt, all | 84.6 ± 0.7 | 82.2 ± 0.7 | 78.1 ± 0.7 | interval only: 78.1 um (covariance forecast) to 84.6 um (measured stand-in); straight line, informational only: 82.2 um; fewer than 3 fine-step points with >= 98 % of tracks on unchanged clusters (1 of 4 scanned) | 6 (median 6) / 6 (median 6) |
| prompt, |eta| 0-1.1, pT 2-5 GeV | 45.5 ± 0.3 | 42.8 ± 0.3 | 39.0 ± 0.3 | interval only: 39.0 um (covariance forecast) to 45.5 um (measured stand-in); straight line, informational only: 42.8 um; fewer than 3 fine-step points with >= 98 % of tracks on unchanged clusters (1 of 4 scanned) | 6 (median 6) / more than 8 (median more than 8) |
| prompt, |eta| 0-1.1, pT >= 5 GeV | 30.1 ± 0.7 | 26.4 ± 0.8 | 21.7 ± 0.5 | interval only: 21.7 um (covariance forecast) to 30.1 um (measured stand-in); straight line, informational only: 26.4 um; fewer than 3 fine-step points with >= 98 % of tracks on unchanged clusters (1 of 4 scanned) | 7 (median 7) / more than 8 (median more than 8) |
| prompt, |eta| 1.1-1.8, pT 2-5 GeV | 100.8 ± 1.0 | 98.8 ± 1.0 | 96.3 ± 0.9 | interval only: 96.3 um (covariance forecast) to 100.8 um (measured stand-in); straight line, informational only: 98.8 um; fewer than 3 fine-step points with >= 98 % of tracks on unchanged clusters (1 of 4 scanned) | 6 (median 6) / 6 (median 6) |
| prompt, |eta| 1.1-1.8, pT >= 5 GeV | 44.9 ± 2.0 | 41.1 ± 2.0 | 38.5 ± 1.7 | interval only: 38.5 um (covariance forecast) to 44.9 um (measured stand-in); straight line, informational only: 41.1 um; fewer than 3 fine-step points with >= 98 % of tracks on unchanged clusters (1 of 4 scanned) | 7 (median 7) / more than 8 (median 8) |
| prompt, |eta| 1.8-2.4, pT 2-5 GeV | 264.5 ± 3.0 | 262.8 ± 2.9 | 257.3 ± 2.9 | interval only: 257.3 um (covariance forecast) to 264.5 um (measured stand-in); straight line, informational only: 262.8 um; fewer than 3 fine-step points with >= 98 % of tracks on unchanged clusters (1 of 4 scanned) | 5 (median 5) / 5 (median 5) |
| prompt, |eta| 1.8-2.4, pT >= 5 GeV | 120.7 ± 6.4 | 118.5 ± 6.6 | 109.2 ± 5.8 | interval only: 109.2 um (covariance forecast) to 120.7 um (measured stand-in); straight line, informational only: 118.5 um; fewer than 3 fine-step points with >= 98 % of tracks on unchanged clusters (1 of 4 scanned) | 6 (median 6) / more than 8 (median 7) |
| prompt, |eta| 1.1-2.4, pT 2-5 GeV | 165.2 ± 1.4 | 163.5 ± 1.6 | 159.4 ± 1.4 | interval only: 159.4 um (covariance forecast) to 165.2 um (measured stand-in); straight line, informational only: 163.5 um; fewer than 3 fine-step points with >= 98 % of tracks on unchanged clusters (1 of 4 scanned) | 5 (median 5) / 5 (median 5) |
| prompt, |eta| 1.1-2.4, pT >= 5 GeV | 67.2 ± 2.2 | 63.5 ± 2.4 | 58.5 ± 1.9 | interval only: 58.5 um (covariance forecast) to 67.2 um (measured stand-in); straight line, informational only: 63.5 um; fewer than 3 fine-step points with >= 98 % of tracks on unchanged clusters (1 of 4 scanned) | 6 (median 6) / more than 8 (median 8) |

AAAI, bending-angle only, float: covariance forecast d0 34.9 ± 0.2 µm (measured 35.8 ± 0.2), z0 78.7 ± 0.7 µm (measured 85.3 ± 0.7).

#### IAAA: d0 against the y resolution

Points of the straight line: network_float, down_y_7b, down_y_8b, down_y_9b, down_y_10b. Below the 98 % same-clusters rule: down_y_7b (same clusters as network, float: 0.974).

| cell | measured upper bound [µm] | form A, straight line [µm] | form B, covariance forecast [µm] | reading by the plan's rule | bits needed at the network's base, model (form A / form B denominators; sub-area bits) |
|---|---|---|---|---|---|
| prompt, all | 81.7 ± 0.5 | 81.3 ± 0.5 | 80.0 ± 0.4 | model: 81.3 um, band 79.6-81.8 um; measured upper bound 81.7 um | 7 (median 6) / 7 (median 7) |
| prompt, |eta| 0-1.1, pT 2-5 GeV | 58.3 ± 0.3 | 57.7 ± 0.4 | 57.3 ± 0.3 | model: 57.7 um, band 56.9-58.1 um; measured upper bound 58.3 um | 7 (median 7) / 7 (median 7) |
| prompt, |eta| 0-1.1, pT >= 5 GeV | 25.9 ± 0.5 | 24.9 ± 0.6 | 23.2 ± 0.5 | model: 24.9 um, band 22.7-25.5 um; measured upper bound 25.9 um | 8 (median 8) / 9 (median 9) |
| prompt, |eta| 1.1-1.8, pT 2-5 GeV | 100.5 ± 1.1 | 100.0 ± 0.9 | 99.9 ± 1.1 | model: 100.0 um, band 98.5-100.9 um; measured upper bound 100.5 um | 6 (median 6) / 6 (median 6) |
| prompt, |eta| 1.1-1.8, pT >= 5 GeV | 42.2 ± 1.5 | 40.8 ± 1.6 | 40.8 ± 1.4 | model: 40.8 um, band 39.2-42.7 um; measured upper bound 42.2 um | 8 (median 8) / 8 (median 8) |
| prompt, |eta| 1.8-2.4, pT 2-5 GeV | 142.4 ± 1.5 | 141.8 ± 1.5 | 137.1 ± 1.4 | interval only: 137.1 um (covariance forecast) to 142.4 um (measured stand-in); straight line, informational only: 141.8 um; the two model values are further apart (4.74 um) than the measured change over the fit points (4.14 um) | 6 (median 6) / 7 (median 7) |
| prompt, |eta| 1.8-2.4, pT >= 5 GeV | 74.1 ± 3.5 | 73.3 ± 3.9 | 64.7 ± 3.1 | model: 73.3 um, band 62.1-77.3 um; measured upper bound 74.1 um | 8 (median 8) / more than 10 (median more than 10) |
| prompt, |eta| 1.1-2.4, pT 2-5 GeV | 118.6 ± 0.9 | 118.1 ± 0.9 | 116.4 ± 0.8 | model: 118.1 um, band 115.6-119.0 um; measured upper bound 118.6 um | 6 (median 6) / 6 (median 6) |
| prompt, |eta| 1.1-2.4, pT >= 5 GeV | 53.8 ± 1.9 | 52.8 ± 2.2 | 49.7 ± 1.7 | model: 52.8 um, band 47.6-54.6 um; measured upper bound 53.8 um | 8 (median 8) / 9 (median 8) |

#### IAAA: z0 against the x resolution

Points of the straight line: network_float, down_x_5b, down_x_6b, down_x_7b, down_x_8b. Below the 98 % same-clusters rule: down_x_5b (same clusters as network, float: 0.957); down_x_6b (same clusters as network, float: 0.975).

| cell | measured upper bound [µm] | form A, straight line [µm] | form B, covariance forecast [µm] | reading by the plan's rule | bits needed at the network's base, model (form A / form B denominators; sub-area bits) |
|---|---|---|---|---|---|
| prompt, all | 183.2 ± 1.6 | 180.4 ± 1.7 | 173.0 ± 1.5 | interval only: 173.0 um (covariance forecast) to 183.2 um (measured stand-in); straight line, informational only: 180.4 um; fewer than 3 fine-step points with >= 98 % of tracks on unchanged clusters (2 of 4 scanned) | 5 (median 5) / 6 (median 6) |
| prompt, |eta| 0-1.1, pT 2-5 GeV | 80.9 ± 0.5 | 78.0 ± 0.5 | 75.0 ± 0.5 | interval only: 75.0 um (covariance forecast) to 80.9 um (measured stand-in); straight line, informational only: 78.0 um; fewer than 3 fine-step points with >= 98 % of tracks on unchanged clusters (2 of 4 scanned) | 6 (median 6) / 6 (median 6) |
| prompt, |eta| 0-1.1, pT >= 5 GeV | 43.3 ± 1.0 | 38.2 ± 1.1 | 33.3 ± 0.8 | interval only: 33.3 um (covariance forecast) to 43.3 um (measured stand-in); straight line, informational only: 38.2 um; fewer than 3 fine-step points with >= 98 % of tracks on unchanged clusters (2 of 4 scanned) | 7 (median 7) / more than 8 (median more than 8) |
| prompt, |eta| 1.1-1.8, pT 2-5 GeV | 234.4 ± 2.6 | 232.0 ± 2.5 | 230.2 ± 2.5 | interval only: 230.2 um (covariance forecast) to 234.4 um (measured stand-in); straight line, informational only: 232.0 um; fewer than 3 fine-step points with >= 98 % of tracks on unchanged clusters (2 of 4 scanned) | 5 (median 5) / 5 (median 5) |
| prompt, |eta| 1.1-1.8, pT >= 5 GeV | 101.7 ± 4.9 | 96.6 ± 5.1 | 93.0 ± 4.5 | interval only: 93.0 um (covariance forecast) to 101.7 um (measured stand-in); straight line, informational only: 96.6 um; fewer than 3 fine-step points with >= 98 % of tracks on unchanged clusters (2 of 4 scanned) | 6 (median 6) / 7 (median 7) |
| prompt, |eta| 1.8-2.4, pT 2-5 GeV | 581.7 ± 5.9 | 568.4 ± 6.4 | 538.3 ± 5.5 | interval only: 538.3 um (covariance forecast) to 581.7 um (measured stand-in); straight line, informational only: 568.4 um; fewer than 3 fine-step points with >= 98 % of tracks on unchanged clusters (2 of 4 scanned) | 6 (median 6) / 6 (median 6) |
| prompt, |eta| 1.8-2.4, pT >= 5 GeV | 295.1 ± 13.5 | 275.7 ± 15.0 | 241.4 ± 11.0 | interval only: 241.4 um (covariance forecast) to 295.1 um (measured stand-in); straight line, informational only: 275.7 um; fewer than 3 fine-step points with >= 98 % of tracks on unchanged clusters (2 of 4 scanned) | 7 (median 6) / more than 8 (median more than 8) |
| prompt, |eta| 1.1-2.4, pT 2-5 GeV | 380.0 ± 3.4 | 373.3 ± 3.5 | 369.9 ± 3.3 | interval only: 369.9 um (covariance forecast) to 380.0 um (measured stand-in); straight line, informational only: 373.3 um; fewer than 3 fine-step points with >= 98 % of tracks on unchanged clusters (2 of 4 scanned) | 5 (median 5) / 6 (median 5) |
| prompt, |eta| 1.1-2.4, pT >= 5 GeV | 167.8 ± 6.1 | 163.5 ± 6.5 | 148.4 ± 5.4 | interval only: 148.4 um (covariance forecast) to 167.8 um (measured stand-in); straight line, informational only: 163.5 um; fewer than 3 fine-step points with >= 98 % of tracks on unchanged clusters (2 of 4 scanned) | 6 (median 6) / more than 8 (median 8) |

IAAA, bending-angle only, float: covariance forecast d0 80.1 ± 0.4 µm (measured 81.8 ± 0.4), z0 173.9 ± 1.4 µm (measured 184.2 ± 1.5).


![near full resolution](results/fig/near_full_{s}.png)

![near full resolution](results/fig/near_full_{s}.png)

![near full resolution](results/fig/near_full_{s}.png)

## 8. Flags

- AAAA: d0 or z0 pull RMS outside 1 ± 0.15 in 16 quantization scenario × quantity cases (the baseline's own pulls are outside; see conclusions).
- AAAA: unquantized, no cluster limit, new angle table: z0 better than 'unquantized, no cluster limit' by more than 2 sd in prompt, |eta| 1.1-1.8, pT >= 5 GeV (ratio 0.966 [0.961, 0.991])
- AAAI: d0 or z0 pull RMS outside 1 ± 0.15 in 16 quantization scenario × quantity cases (the baseline's own pulls are outside; see conclusions).
- IAAA: d0 or z0 pull RMS outside 1 ± 0.15 in 8 quantization scenario × quantity cases (the baseline's own pulls are outside; see conclusions).
- AAAA, outside the fixed points: x F / y F / alpha 0 / beta F, all clusters sent: d0 better than "bending-angle only, float (F/F/0/F)" by more than its band (ratio 0.985 [0.983, 0.985], 11.9 sd)
- AAAA, outside the fixed points: x F / y F / alpha 0 / beta F, all clusters sent: z0 better than "bending-angle only, float (F/F/0/F)" by more than its band (ratio 0.982 [0.981, 0.984], 9.1 sd)
- AAAA, outside the fixed points: x F / y F / alpha 3b / beta F: d0 better than "network, float" by more than its band (ratio 0.998 [0.997, 0.999], 2.5 sd)
- AAAA, outside the fixed points: x F / y F / alpha 4b / beta F: d0 better than "network, float" by more than its band (ratio 0.998 [0.998, 0.999], 2.2 sd)
- AAAA, outside the fixed points: x F / y F / alpha F / beta 5b: z0 better than "network, float" by more than its band (ratio 0.997 [0.997, 0.999], 2.6 sd)
- AAAA, outside the fixed points: x F / y F / alpha F / beta 6b: d0 better than "network, float" by more than its band (ratio 0.999 [0.999, 1.000], 2.2 sd)
- AAAA, outside the fixed points: x 600um / y F / alpha F / beta F: d0 better than "network, float" by more than its band (ratio 0.992 [0.990, 0.994], 3.8 sd)
- AAAA, outside the fixed points: x 300um / y F / alpha F / beta F: d0 better than "network, float" by more than its band (ratio 0.990 [0.988, 0.992], 5.4 sd)
- AAAA, outside the fixed points: x 150um / y F / alpha F / beta F: d0 better than "network, float" by more than its band (ratio 0.988 [0.986, 0.989], 8.0 sd)
- AAAA, outside the fixed points: x 75um / y F / alpha F / beta F: d0 better than "network, float" by more than its band (ratio 0.995 [0.993, 0.996], 3.7 sd)
- AAAA, outside the fixed points: x 37.5um / y F / alpha F / beta F: d0 better than "network, float" by more than its band (ratio 0.996 [0.995, 0.997], 4.0 sd)
- AAAA, outside the fixed points: x 9.375um / y F / alpha F / beta F: d0 better than "network, float" by more than its band (ratio 0.998 [0.998, 0.999], 2.4 sd)
- AAAA, outside the fixed points: x F / y 2.34375um / alpha F / beta F: z0 better than "network, float" by more than its band (ratio 0.997 [0.997, 1.000], 2.2 sd)
- AAAA, outside the fixed points: x F / y 600um / alpha F / beta F: d0 pull RMS 1.26 outside 1 ± 0.15 and further out than its float anchor (1.22)
- AAAA, outside the fixed points: x F / y F / alpha 0 / beta F, position errors scaled to the network (forecast): d0 pull RMS 1.26 outside 1 ± 0.15 and further out than its float anchor (1.22)
- AAAA, outside the fixed points: x F / y F / alpha 0 / beta F, position errors scaled to the network (forecast): z0 pull RMS 1.35 outside 1 ± 0.15 and further out than its float anchor (1.22)
- AAAA, outside the fixed points: x F / y F / alpha F / beta F, position errors scaled to the network (forecast): d0 pull RMS 1.26 outside 1 ± 0.15 and further out than its float anchor (1.22)
- AAAA, outside the fixed points: x F / y F / alpha F / beta F, position errors scaled to the network (forecast): z0 pull RMS 1.35 outside 1 ± 0.15 and further out than its float anchor (1.22)
- AAAA, outside the fixed points: x F / y F / alpha F / beta F, all clusters sent: d0 better than "network, float" by more than its band (ratio 0.984 [0.982, 0.985], 12.6 sd)
- AAAA, outside the fixed points: x F / y F / alpha F / beta F, all clusters sent: z0 better than "network, float" by more than its band (ratio 0.982 [0.981, 0.985], 9.5 sd)
- AAAA, outside the fixed points: x 150um / y F / alpha F / beta F, Gaussian noise in place of quantization: d0 better than "network, float" by more than its band (ratio 0.990 [0.989, 0.992], 5.8 sd)
- AAAA, outside the fixed points: x 37.5um / y F / alpha F / beta F, Gaussian noise in place of quantization: d0 better than "network, float" by more than its band (ratio 0.997 [0.996, 0.998], 3.2 sd)
- AAAA, outside the fixed points: x 150um / y 2.34375um / alpha 4b / beta 4b: d0 better than "network, float" by more than its band (ratio 0.989 [0.987, 0.991], 5.0 sd)
- AAAA, outside the fixed points: x 150um / y 4.6875um / alpha 4b / beta 4b: d0 better than "network, float" by more than its band (ratio 0.993 [0.991, 0.996], 3.0 sd)
- AAAI, outside the fixed points: x F / y F / alpha 0 / beta F, all clusters sent: d0 better than "bending-angle only, float (F/F/0/F)" by more than its band (ratio 0.983 [0.982, 0.984], 12.9 sd)
- AAAI, outside the fixed points: x F / y F / alpha 0 / beta F, all clusters sent: z0 better than "bending-angle only, float (F/F/0/F)" by more than its band (ratio 0.979 [0.977, 0.981], 11.7 sd)
- AAAI, outside the fixed points: x F / y F / alpha F / beta 6b: d0 better than "network, float" by more than its band (ratio 0.999 [0.999, 0.999], 2.3 sd)
- AAAI, outside the fixed points: x 600um / y F / alpha F / beta F: d0 better than "network, float" by more than its band (ratio 0.995 [0.993, 0.997], 2.4 sd)
- AAAI, outside the fixed points: x 300um / y F / alpha F / beta F: d0 better than "network, float" by more than its band (ratio 0.991 [0.989, 0.993], 4.8 sd)
- AAAI, outside the fixed points: x 150um / y F / alpha F / beta F: d0 better than "network, float" by more than its band (ratio 0.992 [0.990, 0.993], 5.0 sd)
- AAAI, outside the fixed points: x 75um / y F / alpha F / beta F: d0 better than "network, float" by more than its band (ratio 0.995 [0.994, 0.996], 3.9 sd)
- AAAI, outside the fixed points: x F / y F / alpha 0 / beta F, position errors scaled to the network (forecast): d0 pull RMS 1.26 outside 1 ± 0.15 and further out than its float anchor (1.22)
- AAAI, outside the fixed points: x F / y F / alpha 0 / beta F, position errors scaled to the network (forecast): z0 pull RMS 1.35 outside 1 ± 0.15 and further out than its float anchor (1.22)
- AAAI, outside the fixed points: x F / y F / alpha F / beta F, position errors scaled to the network (forecast): d0 pull RMS 1.26 outside 1 ± 0.15 and further out than its float anchor (1.22)
- AAAI, outside the fixed points: x F / y F / alpha F / beta F, position errors scaled to the network (forecast): z0 pull RMS 1.35 outside 1 ± 0.15 and further out than its float anchor (1.22)
- AAAI, outside the fixed points: x F / y F / alpha F / beta F, all clusters sent: d0 better than "network, float" by more than its band (ratio 0.984 [0.982, 0.985], 11.4 sd)
- AAAI, outside the fixed points: x F / y F / alpha F / beta F, all clusters sent: z0 better than "network, float" by more than its band (ratio 0.979 [0.978, 0.982], 11.6 sd)
- AAAI, outside the fixed points: x 150um / y F / alpha F / beta F, Gaussian noise in place of quantization: d0 better than "network, float" by more than its band (ratio 0.993 [0.991, 0.995], 3.8 sd)
- AAAI, outside the fixed points: x 37.5um / y F / alpha F / beta F, Gaussian noise in place of quantization: d0 better than "network, float" by more than its band (ratio 0.998 [0.996, 0.999], 2.1 sd)
- AAAI, outside the fixed points: x 150um / y 2.34375um / alpha 4b / beta 4b: d0 better than "network, float" by more than its band (ratio 0.995 [0.993, 0.997], 2.6 sd)
- AAAI, outside the fixed points: x 150um / y 4.6875um / alpha 4b / beta 4b: d0 better than "network, float" by more than its band (ratio 0.994 [0.992, 0.997], 2.5 sd)
- IAAA, outside the fixed points: x F / y F / alpha 0 / beta F, all clusters sent: d0 better than "bending-angle only, float (F/F/0/F)" by more than its band (ratio 0.999 [0.999, 0.999], 2.5 sd)
- IAAA, outside the fixed points: x F / y F / alpha 4b / beta F: z0 better than "network, float" by more than its band (ratio 0.998 [0.997, 0.999], 2.1 sd)
- IAAA, outside the fixed points: x F / y F / alpha 5b / beta F: d0 better than "network, float" by more than its band (ratio 0.999 [0.998, 0.999], 2.3 sd)
- IAAA, outside the fixed points: x F / y F / alpha F / beta 6b: d0 better than "network, float" by more than its band (ratio 0.999 [0.998, 0.999], 2.1 sd)
- IAAA, outside the fixed points: x F / y 9.375um / alpha F / beta F: z0 better than "network, float" by more than its band (ratio 0.997 [0.996, 0.999], 2.2 sd)
- IAAA, outside the fixed points: x F / y F / alpha 0 / beta F, position errors scaled to the network (forecast): d0 pull RMS 1.17 outside 1 ± 0.15 and further out than its float anchor (1.14)
- IAAA, outside the fixed points: x F / y F / alpha 0 / beta F, position errors scaled to the network (forecast): z0 pull RMS 1.28 outside 1 ± 0.15 and further out than its float anchor (1.19)
- IAAA, outside the fixed points: x F / y F / alpha F / beta F, position errors scaled to the network (forecast): d0 pull RMS 1.17 outside 1 ± 0.15 and further out than its float anchor (1.14)
- IAAA, outside the fixed points: x F / y F / alpha F / beta F, position errors scaled to the network (forecast): z0 pull RMS 1.28 outside 1 ± 0.15 and further out than its float anchor (1.19)
- IAAA, outside the fixed points: x F / y F / alpha F / beta F, all clusters sent: d0 better than "network, float" by more than its band (ratio 0.999 [0.999, 1.000], 2.6 sd)
- IAAA, outside the fixed points: x F / y F / alpha F / beta F, all clusters sent: z0 better than "network, float" by more than its band (ratio 0.999 [0.999, 1.000], 2.2 sd)
- IAAA, outside the fixed points: x 37.5um / y F / alpha F / beta F, Gaussian noise in place of quantization: d0 better than "network, float" by more than its band (ratio 0.997 [0.996, 0.998], 2.2 sd)
- IAAA, outside the fixed points: x F / y 37.5um / alpha F / beta F, Gaussian noise in place of quantization: z0 better than "network, float" by more than its band (ratio 0.995 [0.994, 0.998], 2.2 sd)

## 9. Limitations

- The angles are placeholders: the barrel-trained PixelAV network stands in on the discs as well; clusters without angle truth keep the CNN stand-in, judged with the network's narrower errors. Nothing here is a statement about the angle quality of the real sensor.
- A particle's secondary clusters (delta rays, fragments) carry the parent's true angle plus a residual, so no angle can reject them here; a real network would not report the parent's direction for them.
- The simulated sensors are 25 × 100 µm, 150 µm thick; the SmartPixels sensor is 12.5 × 50 µm, 100 µm thick. Occupancy and merging are those of the simulated sensor.
- At most three clusters per 2.4 mm sub-area are sent, chosen at random (the chip's real choice is not known); clusters straddling a sub-area edge are not modelled.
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
- Scan outputs and their schema: `~/smartpixels/scratch_local/spixbits/` (units/, SCHEMA.md, RESUME.md, arms.json). This document was made from the units in `/Users/nmangane/smartpixels/scratch_local/spixbits/units`.
