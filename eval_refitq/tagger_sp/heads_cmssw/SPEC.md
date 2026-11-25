# Per-track track-quality heads for CMSSW: specification

Tagger agent, 2026-10-22. This is the contract for the C++ port: the features, the windows, the models, the outputs
and the parity file. It describes the **reference heads**: six independent BDT heads per window, the uncoupled
reference of the joint-heads study (`tagger_v5/joint_heads/PLAN.md`). The jointly trained heads will use the same
features, windows and output definitions, and will be added under `models/` only if they pass. Code: branch
`tagger-v5-joint` of ngtagger-train, `eval_refitq/tagger_sp/joint_heads.py` (features, targets) and
`export_heads.py` (this export).

## 1. Collections, tables and models
| Collection | Nano tables (the extended, 5-parameter family) | Windows | Models trained on |
|---|---|---|---|
| OT | `L1TExtTrack` (one entry per OT track) | one: `all` | OT tracks of IIII (canon_v4), with the OT-only heads |
| SmartPixels | `L1TSmartPixelsExtTrack` (refit), with `L1TExtTrack` (its OT input track) and `L1TSmartPixelsExtRefitHit` (per crossing) | `prompt` / `displaced` | the refit tracks of each mask: one model set per mask AAAA, AAAI, IAAA (canon_v5, refit v3) |

- **Row alignment.** `L1TSmartPixelsExtTrack` and `L1TExtTrack` are 1:1 per event: the same index along axis 1 is
  the same track. A hit belongs to the track whose index along axis 1 equals its `trackIdx` (same event).
- **Model choice.** The SmartPixels model set must match the producer's active-layer mask (A/I on IL1..IL4). The OT
  models are mask-independent.
- **Not covered:** the prompt (4-parameter) family `L1TTrack` / `L1TSmartPixelsTrack`. No model was trained on it;
  applying these models there is not validated.
- **Windows** (SmartPixels only): `prompt` if |d0| ≤ 0.02 cm, else `displaced`, with d0 =
  `L1TSmartPixelsExtTrack_d0`, the refit track's fitted d0 in cm. The boundary value goes to `prompt`. No other use
  of d0 is made.
- **Tracks without a refit** (`spixRefitPerformed` = false): they are scored too, with the SmartPixels models. Their
  refit row carries the input track's parameters, and `spixRefitPerformed` = 0 is a feature.

## 2. Features (model input order = the order below; float32)
Notation: `b.X` = `L1TExtTrack_X`, `r.X` = `L1TSmartPixelsExtTrack_X`, `h.X` = `L1TSmartPixelsExtRefitHit_X`.
`inv(x)` = 1 / max(x, 0.001). The nano columns are the producers' values. `L1TExtTrack` comes from TTTrack, through
DPGAnalysis/Phase2L1TNanoAOD `l1tPh2TrkNanotables_cff.py`; the `cov_*` columns are `TTTrack::helixCovMat` in the
units of the parameter columns.

**Missing values.** Every feature that is missing or not a number is given the value **−999.0**. It must never be
NaN: the trees have no default direction, and the models were trained with exactly −999.0. The refit "sentinel"
columns (features 19-31) arrive from the producer as −999 when undefined, and any value ≤ −998 counts as missing:
use −999.0.

### OT collection: features 1-13 (the OT models use exactly these)
| # | Name | Definition |
|---|---|---|
| 1 | inv_pt | inv(b.pt), pt = `momentum().perp()` [GeV] |
| 2 | tanL | b.tanL |
| 3 | abs_eta | abs(b.eta) |
| 4 | nStubs | b.nStubs (number of stubs of the track) |
| 5 | nmiss_interior | (see the rule below) |
| 6 | chi2XYRed | b.chi2XYRed |
| 7 | chi2ZRed | b.chi2ZRed |
| 8 | chi2BendRed | b.chi2BendRed |
| 9 | trkMVA1 | b.trkMVA1 |
| 10 | sig_kf_rinv | sqrt(abs(b.cov_rInv_rInv)) |
| 11 | sig_kf_phi | sqrt(abs(b.cov_phi_phi)) |
| 12 | sig_kf_tanl | sqrt(abs(b.cov_tanL_tanL)) |
| 13 | sig_kf_z0 | sqrt(abs(b.cov_z0_z0)) |

**nmiss_interior.** Take the lowest 7 bits of `b.hitPattern`. The feature is the number of zero bits strictly
between the lowest and the highest set bit (inclusive range, zeros only).
- It is 0 if hitPattern == 0.
- If hitPattern > 0 but its lowest 7 bits are all zero, the reference code gives 7.

### SmartPixels collection: features 1-38
| # | Name | Definition |
|---|---|---|
| 1-13 | as the OT collection | computed from `L1TExtTrack`, the OT track the refit started from |
| 14 | r_inv_pt | inv(r.pt) |
| 15 | r_tanL | r.tanL |
| 16 | dz0_refit | abs(r.z0 − b.z0) [cm] |
| 17 | dtanl_refit | abs(r.tanL − b.tanL) |
| 18 | dinvpt_refit | inv(r.pt) − inv(b.pt) |
| 19 | spixRefitPerformed | r.spixRefitPerformed (0/1) |
| 20 | spixAnyWindowTruncated | r.spixAnyWindowTruncated (0/1) |
| 21 | spixNCrossings | r.spixNCrossings |
| 22 | spixNAcceptedHits | r.spixNAcceptedHits |
| 23 | spixLayerHitMask | r.spixLayerHitMask (uint8 as a number) |
| 24 | spixMaxWindowMult | r.spixMaxWindowMult |
| 25 | spixChi2IncXTot | r.spixChi2IncXTot |
| 26 | spixChi2IncYTot | r.spixChi2IncYTot |
| 27 | spixChi2IncAlphaTot | r.spixChi2IncAlphaTot |
| 28 | spixChi2ITAtOT | r.spixChi2ITAtOT. Always −999 in refit v3; the trees never split on it |
| 29 | spixChi2ITAtRefit | r.spixChi2ITAtRefit (−999 when the refit was not performed) |
| 30 | spixShiftChi2 | r.spixShiftChi2 (−999 when not invertible; about 49 % of tracks) |
| 31 | spixLogDetRatio | r.spixLogDetRatio (−999 when the refit was not performed) |
| 32 | h_nangle | number of accepted hits with h.hasAlpha |
| 33 | h_chi2_angle_per_cl | Σ (h.chi2IncAlpha × h.hasAlpha) / max(h_nangle, 1) |
| 34 | h_chi2_pos_per_hit | Σ (h.chi2IncX + h.chi2IncY) / max(nacc, 1) |
| 35 | h_mean_wmult | Σ h.windowMult / max(nacc, 1) |
| 36 | h_max_angle_pull | max of a(hit) (0 if no accepted hit) |
| 37 | h_second_angle_pull | the second-largest a(hit): the largest after removing ONE occurrence of the maximum (0 if fewer than 2 accepted hits) |
| 38 | h_max_pos_pull | max over accepted hits of max(abs(h.pullX), abs(h.pullY)) (0 if none) |

**The per-hit aggregates (features 32-38).** They run over the track's **accepted** hits: the rows of
`L1TSmartPixelsExtRefitHit` with `trackIdx` = the track's index along axis 1 and `hitAccepted` = true.
- nacc is their number.
- a(hit) = abs(h.pullAlpha) if h.hasAlpha, else 0.
- On accepted hits, `chi2IncX/Y/Alpha`, `pullX/Y` and `windowMult` are always defined. `pullAlpha` can be −999
  only when hasAlpha is false, and then it is not used.
- The nano stores `chi2IncX/Y/Alpha` with 12 mantissa bits (`bits(12)`). The models were trained on those rounded
  values; the producer's full-precision values differ by less than 2.5e-4 relative.

**Excluded on purpose:**
- the existing heads' input `h_nmerged`: the number of accepted hits with `clusterMerged`, which is TRUTH-ONLY
  (a second simulated contributor above 10 % of the cluster charge);
- every d0-derived quantity, except the window routing;
- the z0 value.

## 3. Outputs (six heads per window, one conifer BDT each)
- **Margin.** Each head's margin m = `init_predict` + the sum of its trees' leaf values, which is conifer's
  `decision_function`. Each head has 100 trees of depth ≤ 3.

| Head | Model file | Output |
|---|---|---|
| clean | `clean.json` | P(clean) = 1 / (1 + exp(−m)) |
| d0 | `d0.json` | m = log σ̂(d0) with σ̂ in µm |
| z0 | `z0.json` | m = log σ̂(z0), µm |
| tanl | `tanl.json` | m = log σ̂(tanL), in units of 1e-5 |
| rinv | `rinv.json` | m = log σ̂(rInv), in units of 1e-6 cm⁻¹ |
| phi | `phi.json` | m = log σ̂(φ), in µrad |

- **σ̂** is the predicted width of the track's residual (reco − truth) of that parameter. It is the Gaussian
  maximum-likelihood width with zero mean, so σ̂² estimates E[r² | features], with r winsorised at its 99.5 % |r|
  in training.
  - This differs from today's tagger heads, whose σ̂ is the quantile half-width (q84 − q16)/2.
  - In the tagger these heads feed in as m (log σ̂) and P(clean). A constituent without a track gets −1, outside
    every width head's range, since log σ̂ > 0 in these units.
- **Model files:** `models/<OT|SmartPixels>/<mask>/<window>/<head>.json`.
  - OT: mask IIII, window `all`.
  - SmartPixels: masks AAAA, AAAI, IAAA, windows `prompt` and `displaced`.
  - `models/MANIFEST.json` holds, per model: the sha256, the tree count, the feature order per collection, and the
    check against the training booster (conifer C++ float, max |difference|).
- **Evaluating the conifer JSON:** feature index i is the i-th feature above. Each file has one class (`n_classes`
  is 2 in conifer's binary form: one tree list), `init_predict` and 100 trees of depth ≤ 3. CMSSW's conifer.h reads
  it directly.
  - **Split rule (essential):** go to the LEFT child when x[feature] **<** threshold (strict). The JSON states
    this in `splitting_convention` ("<"), and conifer.h honours that field.
  - Checked with an independent reader on the parity tracks: with "<" the margins agree to ≤ 1.1e-5 (float32
    against float64 summation). With "<=" they are off by up to 4. Integer-valued features and the −999 sentinel
    sit exactly on thresholds.

## 4. Training (for reference)
- **Truth:** the OT track's TrackingParticle ("otlink"), as for today's heads.
  - **Residual:** reco − TP, with reco the refit row (SmartPixels) or the OT row (OT).
  - **d0, z0:** the TP's d0 and z0.
  - **tanL:** the TP's tanL.
  - **1/R:** q·k/pT(TP). k is measured per table: 0.011424 for the refit table (B = 3.8112 T) and 0.011381 for the
    OT table (3.80 T).
  - **φ:** the TP's φ0, wrapped to (−π, π].
  - **clean:** the OT track is genuine, and has no accepted IT hit whose cluster's TP differs from the OT track's TP
    (or is −1).
- **Events:** TTbar f01-f10 + H→ττ f01-f05, f07, f08 (PU200), the tagger study's training events minus its
  validation events (split by event identity).
- **Model:** XGBoost 3.3, `hist`, depth 3, 100 rounds, learning rate 0.1.
  - Base margins: the logit of the clean fraction, and the log of each residual's standard deviation.
  - Fisher scoring for the width heads.
  - Missing values −999.

## 5. Parity reference
- **Files** in `parity/`:
  - `parity_AAAA_f04_5ev.json`: one record per track;
  - `parity_AAAA_f04_5ev_<OT|SmartPixels>.npz`: the same values, as arrays.
- **Input:** the first 5 events, in entry order, of `canon_v5/spstudy_AAAA_f04_100ev.root`.
- **Record key:** (run, lumi, event, collection, track_index), where track_index is the index along axis 1 in its
  table.
- **Record content:**
  - the window and the model used;
  - the features by name, after the −999 rule;
  - each head's margin, P(clean) and σ̂ = exp(margin).
- **Models used:** the OT records use the IIII OT models, and the SmartPixels records the AAAA models.
- **Expected agreement:** a port that computes the features from the nano's stored values should reproduce them
  exactly (float32), and the margins to float rounding. Computed from the producer's full-precision values, a margin
  can differ only when a feature lies within the nano rounding of a split threshold (features 33-34).

## 6. Jointly trained heads (added 2026-10-22)
- **Location:** `models/joint_A/` (outputs apart, λ = 0.01) and `models/joint_B/` (errors apart, λ = 0.1). Same
  layout as the reference: `<OT|SmartPixels>/<mask>/<window>/<head>.json`, plus each folder's own MANIFEST.json
  (setting, sha256s, checks).
- **Drop-in:** the features, order, windows, missing values, units and output definitions are identical to sections
  2-3, so the joint models swap in for the reference ones.
- **Checks:** conifer C++ equals each booster exactly (all 84 models).
- **Provenance:** the reference models in `models/` are identical to the joint study's own λ = 0 heads (the test
  outputs agree exactly).
- **Which to deploy:** a physics choice. The joint study found no tagger difference between A, B and the reference;
  see the study report.
