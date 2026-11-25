# spixbits scan outputs: schema

Written by `eval_refitq/spixbits/run_scan.py` (branch `spixbits`). Arms and their parameters: `arms.json` beside this
file (the registry frozen at the first start; each arm is named in the SmartPixels frame and in the replay's code
frame). All files are `numpy.savez_compressed`; a file that exists is complete (written to a temporary name, renamed).

**No study result may be read or reported before the physicist rules on the first check (see RESUME.md).**

## Files

- `units/truth/<scenario>_f<NN>_truth.npz`: once per file x scenario.
- `units/<group>/<scenario>_f<NN>_<group>_<kk>.npz`: one unit = up to 8 arms; keys are `<arm>__<field>`.
  Groups, in run order: priority, fixed, scan_down, scan_up, bending, allocations, controls.
- `units/**/*.failed.txt`: traceback of a unit that failed twice with its input present (retried at the next start).

## Axes and pairing

Axis 0 of every array = the tracks of the fixed population of that file x scenario, in the same order in the truth file
and in every arm of every unit: outer-tracker tracks of the prompt refitted collection with a tracking particle
(`L1TTrack_tpIdx >= 0`), particle pT >= 2 GeV, |eta| < 2.4. Pairing key across arms, scenarios and productions:
(`run`, `lumi`, `event`, `track`), `track` = the index of the OT track along axis 1 of its event's `L1TTrack` collection.
The scenarios' files hold the same events in different orders: join on the key, never on position.

Axis 1 where present = 8 visit slots (the refit's visit sequence, outside-in along the OT helix; `slot_surface` gives
the surface of a slot: 1-4 = IL1-IL4, 11-14 = ID1-ID4, -1 = unused slot).

Helix parameter order everywhere: (rInv [1/cm], phi0 [rad], tanL, z0 [cm], d0 [cm]). Covariances in those units.

## Truth file

| key | type | meaning |
|---|---|---|
| run, lumi, event, track | int | pairing key |
| entry | int32 | entry of the event in this scenario's file |
| ot_a (n,5), ot_cov_diag (n,5), ot_pt [GeV], ot_eta, ot_nstubs | float32 / int8 | the OT track's own state, covariance diagonal, pT, eta, stubs |
| tp_pt [GeV], tp_eta, tp_phi0, tp_d0 [cm], tp_z0 [cm], tp_charge, tp_vx, tp_vy, tp_vz [cm] | float32 / int8 | the tracking particle (production vertex vx, vy, vz) |
| tp_from_b, tp_from_c | bool | b / c daughter flags |
| origin | int8 | 0 prompt (not b/c, produced within 100 um of the beam line), 1 b/c daughter, 2 displaced inside IL1, 3 born beyond IL1 (fom.track_truth) |
| disc_going | bool | the track's path contains a disc |
| slot_surface (n,8) | int8 | surface per visit slot |
| crossing_cluster (n,8) | int32 | the particle's crossing cluster on the slot's surface: index along axis 1 of the event's cluster collection, -1 none. Crossing cluster = per particle and module, the particle's cluster nearest its helix crossing in pitch units; if several modules of the surface hold one, the nearest of them |
| n_crossing_clusters (n,8) | int8 | number of crossing clusters on the slot's surface (overlapping modules) |
| crossing_cluster_sent_under_cap (n,8) | bool | False: that cluster is dropped by the cap of three clusters per 2.4 mm sub-area, three kept AT RANDOM (this first scan's rule; the same in every capped arm). In the rerun (prompt_v2 on WDMac) the same name means the cap of three of highest pT from the bending angle: never read these truth files with the rerun's units or the reverse (PLAN.md 4c) |
| crossing_cluster_n_in_subarea (n,8) | int8 | clusters in its sub-area in that event |
| crossing_helix_localX_cm, crossing_helix_localY_cm (n,8) | float32 | the particle's helix crossing on that cluster's module (production helix, no scattering) |

## Per arm (`<arm>__<field>`)

Delivered values: the refit output where the arm's refit ran (`refit`), the OT track's values otherwise.

| field | type | meaning |
|---|---|---|
| a (n,5) | float32 | delivered helix parameters |
| cov (n,15) | float32 | delivered covariance, upper triangle row by row: (0,0),(0,1),...,(0,4),(1,1),...,(4,4) |
| refit | bool | the arm's refit ran (at least minHits accepted) |
| n_crossings, n_accepted | int8 | visited surfaces; accepted hits |
| layer_mask | uint8 | accepted hits: IL_k = bit k-1, ID_k = bit k+3 |
| any_window_truncated | bool | always False for v3 (kept for the format) |
| max_candidates | int16 | largest number of in-window candidates over the visited surfaces |
| chi2_sum (n,4) | float32 | sum over accepted hits of the update's per-quantity chi2, code order: localX, localY, code alpha (= SmartPixels beta), code beta (= SmartPixels alpha); an angle not used or on an underflow / overflow code contributes 0 |
| hit_accepted (n,8) | bool | a hit was accepted in the slot |
| hit_abs_pull (n,8,4) | float16 | \|pull\| of the accepted hit per quantity (same order as chi2_sum): innovation pull of the sequential update, sqrt of its chi2; 0 = not applied |
| hit_candidates (n,8) | int16 | in-window candidates in the slot |
| hit_bits (n,8) | uint8 | accepted cluster: 1 = has code alpha (SmartPixels beta), 2 = has code beta (SmartPixels alpha), 4 = code alpha on an underflow / overflow code, 8 = code beta on one, 16 = cluster without angle truth (class C, the CNN stand-in) |
| hit_cluster (n,8) | int32 | accepted cluster: index along axis 1 of the event's cluster collection, -1 none |
| hit_code (n,8) | int8 | 0 none, 1 the particle's crossing cluster, 2 another cluster of the particle, 3 another particle's cluster, 4 a cluster with no particle |
| hit_choice (n,8) | int8 | the committed two-layer choice of the window opened at the slot: 0 best, 1 runner-up, 2 skip, -1 no window |
| il1_crossing_dx_um, il1_crossing_dy_um | float32 | the arm's emulated position of the particle's IL1 crossing cluster minus its helix crossing, localX (SmartPixels y) and localY (SmartPixels x), um; NaN without one. For the single-hit resolution axis (use p >= 40 GeV) |
| hit_rank_chi2 (n,8) | float16 | the accepted (applied) candidate's two-layer chi2 (positions + the arm's ranking angles; with the one-sided cost of a flag code) |
| window_scores (n,8,3) | float16 | committed scores of the window opened at the slot: best, runner-up, skip (NaN none) |
| hit_candidates_classC (n,8) | int16 | in-window candidates without angle truth (class C); share = this / hit_candidates |
| crossing_in_window (n,8) | bool | the particle's crossing cluster (truth file) was an in-window candidate in the slot (in a capped arm: sent and in the window) |
| crossing_chi2 (n,8) | float16 | its two-layer chi2 there (NaN if not in the window); compare with the window's skip price to count correct clusters priced out (the "unusable" control's price shift is not included) |
| forced_a (n,5), forced_cov (n,15), forced_refit | float32 / bool | the arm's measurements and errors on the clusters "implemented now" accepted (precision effect; in capped arms "hit-choice effect" = free-running minus this = hit choice + cap availability); covariance upper triangle as `cov`; OT values where no forced refit |

Notes
- Correct cluster lost: outside the window = `crossing_cluster >= 0` and not `crossing_in_window`; in the window but
  not accepted = `crossing_in_window` and `hit_code != 1` (ranking loss if another cluster was accepted, skip-price loss
  if `hit_choice == 2` in the window that covered the slot). float16 diagnostics are clipped at +-6e4.
- The forced refit uses a cluster even where the cap would not have sent it.
- `implemented_now` is recomputed inside every unit (it supplies the forced clusters) but stored only in the priority unit.
- Positions are quantized with a per-cluster grid phase, angle residuals drawn per cluster; both are hashes of
  (run, lumi, event, detId, stored localX and localY bits): identical in every arm, scenario and restart.
