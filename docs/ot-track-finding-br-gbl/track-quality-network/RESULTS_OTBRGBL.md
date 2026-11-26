# Track-quality network and clean forest on the OT ranking + broken-line chain's own tracks (_OTBRGBL): results

The study agent's final report (Thu Nov 26, 15:16 CST), filed here with my checks added (section "Checked by the
coordinator"). Plan and deviation log: `PLAN_OTBRGBL.md` beside this file. Full tables: `results_OTBRGBL/` (copies of
`scratch_local/ot_tf_tq_net/out_OTBRGBL/*.md`; `summary_otb.md` first). Comparison and cost numbers:
`scratch_local/ot_tf_tq_net/out_OTBRGBL/cmp_*.json`, `cost_all_OTBRGBL.json`. Code: `scratch_local/ot_tf_tq_net/`
(repo copy `eval_refitq/ot_tf_tq_net/`; `*_otb.py` and `trees2.py` are new, the `_OT` scripts are parametrized by
`TQ_OUT` / `TQ_FEAT` / `TQ_TAG` with defaults that reproduce `_OT`).

**Input tracks:** the chain's own tracks from the OT study's phase-4 records (`scratch_local/ot_tf_brgbl/out/rec_OTBRGBL/`):
- prompt chain: the rule's end state (4-parameter fit, d0 = 0; charge-bit keys, field correction, τ 0.6, price 50,
  χ²/ndf < 30, 62 slots);
- displaced chain: point (a) (5-parameter fit, τ 0.3, no χ² cut, field correction).

**Baseline:** the hybrid's Kalman filter + its TrackQuality BDT as the canon_v5 nano gives them, uncorrected:
- `L1TTrack` + `trkMVA1` (5-parameter KF in this nano, d0 free; production prompt is 4-parameter);
- `L1TExtTrack` + `trkMVA1` (today's prompt-trained BDT applied to the extended tracks).

**Files:** training TTbar 1, 2, 3, 5, 7; validation TTbar 8; test TTbar 9, 10; second test H→ττ 1-5. TTbar 4, 6 and
H→ττ 7, 8 were never opened (`tqcommon.CLOSED`). The training files are in-sample for the chain, as accepted by the
physicist. Errors are paired event-bootstrap; "passes" means no head worse beyond 2 paired errors on test, H→ττ and
validation, against trees_OTBRGBL of the same layout.

## Answer

1. **The training tracks are the chain's.** The agent's code reproduces the OT study's closure from the records:
   - prompt test 96.0711 %, 2.48 fakes, 10.005 duplicates per event;
   - `L1TTrack` 92.81 %, 3.085 fakes;
   - displaced point (a) 87.46 %, 44.3 fakes, against `L1TExtTrack` 82.64 %, 60.4 fakes.
2. **Selection: chain + clean forest beats hybrid + BDT** (test TTbar 9, 10; cuts matched on validation TTbar 8).
   - **Prompt** (separate forest): +3.3 / +3.0 / +2.6 ± 0.1 efficiency points at the hybrid's uncut / 50 % / 25 % fake
     rates. Fakes are equal or fewer, with 1.4-4.2 fewer duplicates per event. H→ττ: +3.0 / +2.7 / +2.3.
   - **Displaced:** +4.8 / +4.5 / +4.6 ± 0.7 points. At `L1TExtTrack`'s own efficiency (82.7 % against 82.6 %) the
     chain keeps **3.0 fakes per event against 60.4** (3.4 with the shared forest).
   - The full input list beats a retrain on today's seven BDT inputs: AUC +0.016 prompt, +0.063 displaced. This
     differs from `_OT`, where retraining gave most of the gain.
3. **Targets** (8 bits; multiplications per network; full verdict table in `results_OTBRGBL/summary_otb.md`):

   | target | shared network (one for both chains) | separate prompt | separate displaced |
   |---|---|---|---|
   | low: start radius + d0 width + d0 output | **7,264 passes** (also at 6 bits); 3,750 fails displaced start radius on H→ττ, validation | 7,072 passes | **3,542 passes** |
   | next: + z0 width and correction | fails prompt z0 width at every size | 7,120 passes | 6,928 passes |
   | ideal: five widths + start radius | 7,336: passes prompt; displaced start radius worse on validation | **fails**: under-trained (deviation 10) | 6,952 passes |
   | stretch: + five corrections | **7,456 passes every head, both chains, all samples** | 3,774 and 7,264 fail z0 width on H→ττ only | 7,072 passes |

   - The shared network is worse than the separate one on the displaced chain: d0 width −0.12 to −0.15 nats, start
     radius −0.005 to −0.011.
   - The smallest size (about 1,700) fails everywhere. Removing the ranking scores from the inputs helps no head.
   - The z0 correction gains almost nothing (−15 µm on a 2.15 mm core).
4. **d0** (the physicist's priority; core of estimate − truth, test; particles both find):
   - **Prompt chain** (fit d0 = 0) against `L1TTrack`'s 5-parameter KF d0:
     - b/c daughters: 259 against 321 µm (−62 ± 25);
     - displaced particles: 952 against 607 µm (+346 ± 28), which fails the declared rule;
     - the flat-|true d0| form fails the same way.
   - **Displaced chain after selection**, at the efficiency of `L1TExtTrack`'s point (3.0 against 60.4 fakes):
     - the chain's fit alone matches `L1TExtTrack`: 851 against 798 µm (+53 ± 100); 95 % width 7.6 against 6.0 mm
       (within errors); H→ττ 756 against 613 µm (+143 ± 110);
     - the network's d0 correction makes it worse there (+218 to +331 µm against the hybrid). The network was trained on
       all point-(a) tracks, wrong stubs included;
     - b/c daughters: 5-17 particles both find, too few to quote;
     - at the looser points the cores are 1.2-2.0 mm against 0.8 mm (the wrong stubs).
5. **Other parameters** (prompt particles, stretch shared network, test, against the 5-parameter `L1TTrack`):
   - 1/R −37 %, φ0 −62 %; z0 +2.9 %, tanλ +5 % (the fit alone: z0 +3.6 %, tanλ +7.5 %);
   - the corrections narrow tanλ by 2.3 %, and the displaced class's 1/R, φ0 and d0 by 11-15 %.
6. **Costs** ([E] estimated unless marked measured). Today's BDT: 60 trees × depth 3, 12.5-36 ns, about 3.3k LUTs,
   0 DSPs.
   - **Track rate per nonant-event**, against 162 clocks (one copy per network per Apollo):

     | stream | mean | 99.9 % | largest | over 162 |
     |---|---|---|---|---|
     | prompt chain | 22.4 | 54 | 58 | 0 |
     | displaced chain | 8.2 | 83 | 141 | 0 |
     | both (shared network) | 30.6 | 122 | 176 | 1 of 5,400 (0.02 %) |

   - **Shared stretch 7,456:**
     - 2,814 DSP48E2 packed: 22.9 % of a VU13P, 11.5 % of the Apollo (4,923 unpacked);
     - about 129k LUTs, about 118k flip-flops, 0 BRAM;
     - 36-50 clocks at 360 MHz (100-139 ns).
   - **Separate stretch** (prompt 3,774 + displaced 7,072): 4,166 DSPs packed (17 % of the Apollo). The prompt
     network fails z0 width on H→ττ.
   - **Shared low 7,264:** 2,704 DSPs packed (11.0 % of the Apollo), 126k LUTs.
   - **Clean forest 100 × 3:** 8.3k LUTs (0.24 % of the Apollo), 12 clocks, run beside the network; two forests if
     separate.
   - **Measured:**
     - ap_fixed C++ (hls4ml headers) equals the fixed-point model to 0 LSB on 56,735 test tracks × 11 outputs (shared
       low 7,264);
     - da4ml all-LUT form of that network: 88,596 adder bits (about LUTs), 0 DSPs, adder depth 13 / 13 / 10 / 9.
   - **Latency [E]:**
     - chain + network ≈ 1.23-1.29 µs (the span the OT study replaced) + 11 ns (field correction) + 0.10-0.14 µs;
     - hybrid: 2.54-2.99 µs + 12.5-36 ns;
     - so the chain stays about 1.1-1.7 µs shorter on the same step model.

**The agent's recommendation, for the physicist to weigh:**
- **Shared layout at about 7,400 multiplications:** one network meets the stretch target at about 11.5 % of the
  Apollo's DSPs, with 0.02 % overflow.
- **Separate layout:** no overflow and better on the displaced chain, at about 17 % of the DSPs. The separate prompt
  network has the H→ττ z0-width shortfall and the under-trained ideal.
- **Both layouts:** keep the clean forest as is. Do not apply the displaced d0 correction after selection until it is
  retrained on selected tracks.

## Checked by the coordinator (15:17-15:19 CST)

- **Verdicts:** read from `summary_otb.md`; they match the report.
- **Track rates:** read from `cost_all_OTBRGBL.json` (`rate`, `rate_per_chain`); they match. The interim's "about
  0.1 %" overflow was wrong; it is 1 of 5,400.
- **d0 after selection:** read from `cmp_stretch6000_shared.json`, `cmp_stretch6000_sep.json` and
  `cmp_stretch3000_sep.json`; they match. Two additions to the report:
  - **The prompt chain's b/c "gain" is the zero estimate.** The fit alone (d0 = 0) gives a core of 254 µm for b/c
    daughters, and the network gives 254 µm (hybrid 321). The network adds nothing there: zero is closer to the small
    true d0 of b/c daughters than the KF's d0 is. On displaced particles the network moves the zero estimate from 1,091
    to 929 µm (95 % width 6.1 → 3.5 mm), against the KF's 607. The prompt chain plus network does not carry the
    displaced d0 the 5-parameter KF does.
  - **The production prompt hybrid fits 4 parameters (d0 = 0).** Against it, the prompt chain loses no d0. The 607 µm
    comes from this nano's 5-parameter `L1TTrack`. In production the displaced d0 comes from the extended (displaced)
    tracks, and there the chain's fit alone matches `L1TExtTrack` after selection.
  - The displaced-chain comparison rests on 186-339 particles per point, hence the ±100 µm errors.

## Deviations (PLAN_OTBRGBL.md section 9, summarized)

1. **Clean label (minor):** the either-cluster rule, which reproduces `L1TTrack_genuine` on 99.1 % of tracks (the
   plan's both-clusters form: 92.5 %). It equals the records' `label_clean`.
2. **Bend residual (minor):** the chain's own `bendres` is forwarded.
3. **Residuals (declared choice):** `u_fit` / `v_fit` are forwarded; `best_score` is not used.
4. **Training files:** in-sample for the chain (accepted).
5. **Displaced selection set:** prompt end-state tracks ∪ displaced records, with no second duplicate removal between
   them. Point (a)'s fakes move by +0.01.
6. **Operations:** a particle-table memory fix; the shared start-radius forest's validation loss computed per threshold
   (`trees2.py`, peak 1.38 GB); the network's calibration sample size.
7. **Flagged: two flaws in the declared correction recipe, fixed after the first low-target numbers**, under new names
   (`_s500` forests, `_cs` networks). The declared form is kept for the low target (`tables_otb_low.md`).
   - (a) The prompt chain's d0 loss unit was the true-d0 spread (10 µm), which clipped targets at ±200 µm; it is now a
     constant 500 µm.
   - (b) The correction outputs are scaled by the unit table, so the network learns t/σ.
8. **Disk:**
   - ideal and stretch keep 8-bit predictions only;
   - next and stretch ran in the fixed form only;
   - trials: 3 seeds per network, 10 per tree.
9. **Coordinator's two additions:** d0 after selection; rate per chain.
10. **Separate prompt ideal under-trained, not re-run.** On the prompt chain there is no d0 estimate, so the d0 width
    learns the spread of the true d0, which has heavy tails. That dominates early stopping, and the networks stopped at
    pass 1-11 of 80. The remedy is a recipe choice for the physicist.

The lane guard stopped five jobs (builder ×3, cost/da4ml, one evaluation). Each was rerun slimmer, and no result was
lost. Disk: 0.955 GB of the 1.0 GB budget. Nothing was deleted or written to WDMac, and no git, CMSSW or EOS was used.
