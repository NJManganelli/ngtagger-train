# Track-quality network at the track-finding processors (network_OT) and clean trees_OT: results

The study agent's final report (written Thu Nov 26 02:36 CST), filed here unchanged in substance. Plan and deviation log:
`PLAN.md` beside this file. Full tables: `results/` (copies of `scratch_local/ot_tf_tq_net/out/*.md`; `summary_all.md`
first). Code: `scratch_local/ot_tf_tq_net/` (repo copy `eval_refitq/ot_tf_tq_net/`).

All models read canon_v5 AAAA `L1TTrack` (the prompt hybrid with a 5-parameter Kalman filter, d0 free) and its OT stubs
only, so every model and table carries `_OT`. File roles: training TTbar 1, 2, 3, 5, 7; validation TTbar 8; test TTbar
9, 10; second test H→ττ 1-5. TTbar 4, 6 and H→ττ 7, 8 were never opened. Errors are paired event-bootstrap (200
resamples); "better / worse" means beyond 2 paired errors.

## Answer

1. **Low target (start-radius output + d0 correction + d0 width): met at the smallest size**, 1,352 multiplications
   per track (991 needing a DSP), 8 bits. Against the OT-only trees on TTbar test:
   - d0 width better: +0.022 ± 0.002 nats per track;
   - start radius matches: −0.0006 ± 0.0004;
   - the d0 correction narrows the prompt core 607 → 409 µm (−33 %) and the displaced core −74 ± 22 µm; b/c daughters
     −24 ± 12 (within errors);
   - nothing worse on H→ττ or on validation.

   At 6 bits the smallest size fails on the start radius (−0.0020 ± 0.0005); the 2,944-multiplication size passes
   everything at 6 bits.
2. **The d0 correction is partly a learned beam-line prior** (about half of the prompt gain). No d0 value is an input,
   but the outer barrel layers' r-φ residuals carry the fit's own d0 (R² 0.40): a Kalman filter leaves earlier stubs'
   residuals correlated with its final state, under every helix form tried, including the KF's own.
   - Effect: b/c daughters with |true d0| > 100 µm are pulled toward zero (median signed error: fit −17 µm, corrected
     −94 µm).
   - Trained with flat |true d0| weights (truth as a loss weight only): prompt −110 µm (−18 %), b/c −26 ± 9 (better),
     displaced −90; pull −44 µm.
   - On 5-parameter tracks the 1/R and φ0 corrections are correlated with d0, so they probably carry the same effect:
     in effect a partial beam constraint.
   - The physicist's choice (natural mix / flat / both as two outputs) is open; both are measured.
3. **Next target (z0 width + z0 correction added): not met at any size.**
   - z0 width short of its tree at 8 bits: −0.031 ± 0.005, −0.021 ± 0.005, −0.017 ± 0.005 nats at 1,376 / 2,976 /
     5,824 multiplications (tree information 0.774).
   - The z0 correction gains nothing (prompt core ±1 µm of 2,302 µm); the trees gain nothing either (−11 ± 7). The
     KF's z0 is already at what these inputs hold.
4. **Ideal target (five widths + start radius): borderline.**
   - Passes every head on TTbar test at 2,992 and 5,848 multiplications (8 bits): z0 −0.007 ± 0.005 and −0.008 ± 0.005.
   - z0 width short on H→ττ (−0.012 ± 0.004, −0.011 ± 0.004) and on validation at 2,992 (−0.013 ± 0.005): about 1-2 %
     of the z0 information.
   - Every other head matches or is better: d0 +0.037, 1/R +0.017, φ0 +0.034 nats; start radius +0.0005 (2,992),
     +0.0017 (5,848).
   - The declared remedy (z0 loss weight 2 at 2,992) passes validation, so the rule adopts it, but fails z0 on test
     (−0.016 ± 0.005). Reported as found; no switch based on test.
   - At 1,388 multiplications it fails (z0 −0.033, start −0.0015).
5. **Stretch (+ five corrections): not met.** z0 width short at every size (3,072: −0.023 ± 0.005). Corrections at
   3,072, 8 bits, test: d0 prompt −26 %; 1/R prompt −33 %, b/c −30 %, displaced −18 %; φ0 prompt −9 % (trees −28 %);
   z0 and tan λ nothing. Caveat of item 2 for d0, 1/R and φ0.
6. **Clean trees_OT beat the hybrid's TrackQuality BDT score (trkMVA1).** Test TTbar, label `L1TTrack_genuine`, 100
   trees × depth 3:
   - AUC 0.970 against 0.931 (+0.039 ± 0.003);
   - clean-track efficiency at 10 % of non-clean kept 0.923 against 0.832 (+0.091 ± 0.023); at 1 %: 0.53 against 0.11;
   - information +0.018 ± 0.001 nats; H→ττ agrees (AUC +0.042, efficiency at 10 % +0.110 ± 0.039);
   - most of the gain is retraining: the same recipe on today's seven BDT inputs gives AUC 0.967;
   - on the label "has a particle" (closer to the BDT's own target) the trees still lead: AUC +0.022 ± 0.004,
     efficiency at 10 % +0.040 ± 0.010;
   - the 3-bit hardware word hwMVAQuality has AUC 0.754.
7. **Costs (estimated unless marked measured): one copy per Apollo is enough.** A nonant-event has at most 62 tracks
   (99.9 % 54, mean 20.7) against 162 clocks per event at 360 MHz. Low-target network 2.3 % of the Apollo's DSPs (4.0 %
   unpacked); ideal at 2,992 5.1 % (8.9 %). About 30-40 clocks over today's BDT. Bit-exactness measured: a C++ build
   with ap_fixed types (hls4ml headers) reproduces the study's fixed-point network exactly (0 LSB, 38,177 test tracks ×
   11 outputs, smallest low-target network, 8 bits).
8. **4-parameter line: not run** (the physicist's word pending). Feasible if the OT agent reruns its 4-parameter KF on
   all 13 files with each track's stub rows and χ² terms recorded (about 40 minutes of lane). A proxy refit (option
   (ii)) is prepared in `fit4.py` and refuses to run.

## Numbers

**Track rate** [measured, TTbar PU200, training + validation]: tracks per nonant-event mean 20.7, median 20, 99 % 42,
99.9 % 54, largest 62. One copy taking a track per clock suffices; a copy reused every second clock (81 slots) would
also fit and halve the DSPs [estimate].

**Per target, 8 bits, TTbar test** (network minus trees, nats per track; start radius as gain in log-loss; tree
references: d0 0.721, z0 0.774, tan λ 0.683, 1/R 0.708, φ0 0.589, start-radius loss 0.1859):

| target, multiplications (needing a DSP) | test | H→ττ | validation |
|---|---|---|---|
| low 1,352 (991) | pass | pass | pass |
| low 2,944 (2,149) | pass (also at 6 bits) | pass | pass |
| low 5,776 (4,299) | pass, start +0.0015 | pass | pass |
| next 1,376 / 2,976 / 5,824 | z0 width worse | z0 worse | z0 worse |
| ideal 1,388 (1,027) | z0, start worse | z0 worse | z0 worse |
| ideal 2,992 (2,197) | pass | z0 −0.012 ± 0.004 | z0 −0.013 ± 0.005 |
| ideal 5,848 (4,371) | pass (6 bits: z0 worse) | z0 −0.011 ± 0.004 | pass |
| stretch 1,448 / 3,072 / 5,968 | z0 worse (1,448: also tan λ, start) | z0 worse | z0 worse |

Float and 6 bits for every configuration are in the tables; for the ideal 5,848 network and the stretch ladder, float
and 6 bits are on TTbar test only (disk, deviation 5).

**Costs per copy [estimate]** (the SmartPixels cost model: adder trees, activations, encoders, the start read-out, the
11 bend-residual products; DSP48E2 with two 8-bit products per DSP, ÷ 1.75; % of one VU13P / of the Apollo):

| network | DSPs packed (unpacked) | % VU13P / % Apollo (packed) | LUTs 8 b (6 b) | FFs | clocks at 360 MHz | BRAM |
|---|---|---|---|---|---|---|
| low 1,352 | 567 (991) | 4.6 / 2.3 | 26,400 (21,200), 1.5 % | 23,900 (0.7 %) | 33-46 (92-128 ns) | 0 |
| low 2,944 | 1,228 (2,149) | 10.0 / 5.0 | 53,700 | 49,300 | 35-48 | 0 |
| ideal 2,992 | 1,256 (2,197) | 10.2 / 5.1 | 54,500 (3.2 %) | 50,200 | 35-48 | 0 |
| ideal 5,848 | 2,498 (4,371) | 20.3 / 10.2 | 103,800 (6.0 %) | 96,400 | 36-50 | 0 |
| stretch 3,072 | 1,302 (2,277) | 10.6 / 5.3 | 56,000 | 51,600 | 35-48 | 0 |
| clean forest 100 × 3 | 0 | 0 | 8,300 (0.48 % / 0.24 %) | 1,900 | 12 | 0 |
| clean forest 100 × 4 | 0 | 0 | 17,000 (0.98 %) | 2,600 | 13 | 0 |

- **da4ml [measured]:** the all-LUT form of the low 1,352 network: 19,256 adder bits (about LUTs), 0 DSPs; per layer
  trunk 13,599 + 2,422, outputs 281 + 247, start radius 1,718 + 989; adder depth 12 / 10 / 9 / 8 along the
  start-radius path.
- **Today's BDT [public]:** 60 trees of depth 3. CMS, Fast ML 2020: 3 clocks at 240 MHz, 0.14 % of a VU9P's LUTs (about
  1,650), 0.03 % FFs, 0 DSPs. A later talk: 13 clocks, under 0.3 % of a VU13P. So the network adds about 30-40 clocks
  (0.08-0.11 µs) at the end of the TFP chain.

**Construction checks [measured]:** the bend residuals reproduce the hardware bend χ² (correlation 0.989, median ratio
0.995); the helix d0-term sign is fixed by the residual spread (0.093 against 0.227 cm). Trials: 5 seeds per
configuration, 0 failed; outlying trials discarded only in two configurations (counts in the tables). Trees: 20 trials,
best by validation.

## Deviations (PLAN.md section 10; all minor except the flagged reference fix)

1. Correction forests: Huber loss scaled by median(σ)² (otherwise Hessians ~1e-5 stop every split).
2. Start-radius forest trials run 5 per process (first run stopped by the memory guard at 1.51 GB; same trials, seeds).
3. **Reference bug, corrected after the first low-target numbers:** the start-radius forest lacked |d0| (SmartPixels
   start trees read the d0 pair). Retrained, all distilled networks retrained, first evaluation withdrawn (kept in
   `out/superseded/`). The start verdict changed from "network better" to "matches".
4. The d0 prior finding, and the flat-|true d0| diagnostic variant added (truth only as a loss weight).
5. Disk, approved: float16 predictions from the ideal 5,848 ladder on; float and 6-bit verdicts there on TTbar test only.
6. Flat weights act on the d0 term only.
7. Evaluation split per target (one joint process passed 1.46 GB). Same resamples.
8. z0 loss weight 2 at the ideal 2,992 size: adopted by the validation rule, fails on test; reported as found.

`out/diag_d0.json` holds the flat network's diagnostic; the natural network's (R² 0.405, b/c pull −94 µm, prompt slope
−0.22) is in PLAN.md deviation 4.

## Not done

The KF-covariance side variant for the start radius, best-3 ensembles, and conifer synthesis of the forests (the forest
cost is a comparator count).

## Sources for today's BDT (public)

- Track quality ML models on FPGAs, CMS, Fast ML 2020:
  https://indico.cern.ch/event/924283/contributions/4105200/attachments/2153984/3632646/Fast_ML_v2.pdf
- Track and vertex finding for the CMS L1 trigger:
  https://indico.cern.ch/event/1103637/contributions/4821840/attachments/2453566/4204816/CB_Track_and_Vertex_Finding_for_the_CMS_Level-1_Trigger.pdf
- Harnessing tracks, Fast ML:
  https://indico.cern.ch/event/1283970/contributions/5554370/attachments/2720758/4726769/CB_HarnessingTracks_FastML.pdf
