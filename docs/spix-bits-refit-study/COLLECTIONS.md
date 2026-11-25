# Which track collection each product is on

2026-11-13. Ruling of the physicist: **the prompt collection (the 5-parameter prompt fit) is the baseline; the
extended, displaced-capable collection is a beyond-baseline track scenario**, worth studying, labelled as such.
Nothing made on the extended collection is renamed or deleted.

Words: a *detector scenario* is IIII (no SmartPixels layers: the OT-only reference), AAAA, AAAI or IAAA; a
*quantization scenario* is one choice of bits for the SmartPixels cluster outputs x / y / α / β.

## The two chains in the files

| | prompt (baseline) | extended (beyond baseline) |
|---|---|---|
| OT tracks | `L1TTrack` | `L1TExtTrack` |
| SmartPixels refit tracks | `L1TSmartPixelsTrack` (+ `L1TSmartPixelsRefitHit`) | `L1TSmartPixelsExtTrack` (+ `L1TSmartPixelsExtRefitHit`) |
| PUPPI candidates (`l1TrackIdx` → the SmartPixels table) | `L1PuppiCand` | `L1ExtPuppiCand` |
| jets and their constituents | `L1puppiJetSC4` + `L1SC4JetCands` | `L1puppiJetSC4NG` + `L1SC4NGJetCands` |
| tracks per TTbar event (canon_v5, AAAA) | 189 | 267 |
| jets per event | 15.3 | 15.3 |

Checked on the files (not assumed):
- **`L1TTrack` is the 5-parameter fit** in canon_v4 (IIII), canon_v5 (AAAA / AAAI / IAAA, TTbar and H→ττ) and the grid
  slim tagger tier: its d0 is non-zero on every track (a 4-parameter fit would store 0). `L1TSmartPixelsTrack` has
  `spixRefitVersion` 3 in the slim tier.
- The prompt and extended track tables have the same columns (69 + 69 in canon_v5), so **all 38 inputs of the
  track-quality heads exist on the prompt collection**.
- **The slim tagger tier (SD card, read-only) carries the whole prompt chain in all four detector scenarios**: both
  track tables, the prompt refit hits, `L1PuppiCand` with a filled `l1TrackIdx` (78 % of candidates), `L1SC4JetCands`,
  `L1puppiJetSC4`. Usable files of 100 events: IIII 90, AAAA 87, AAAI 88, IAAA 90; 8,500 events common to the four.
- **What the prompt side lacks:**
  - the six CMSSW-computed head columns (`head_clean`, `head_d0`, …): they exist on `L1TExtTrack` and
    `L1TSmartPixelsExtTrack` only. On the prompt collection the heads are computed in Python (below).
  - `L1puppiJetSC4` has pt, eta, phi, et only: **no stock NG tagger scores** (`bTagScore` …; those are on
    `L1puppiJetSC4NG`). Retraining needs constituents and labels only, so training is not affected; the analysis's
    "stock tagger at the menu working point" comparison has no prompt-chain counterpart (stored as NaN).
- Samples beyond the slim tier: canon_v5 TTbar 10 files × 100 events and H→ττ 7 files × 50 events per detector
  scenario with SmartPixels; canon_v4 the same for IIII. Both chains are in them.

## Products of the bits study

| product | where | collection |
|---|---|---|
| resolution scan, version 1 (random cap) | `WDMac/…/spixbits/internal_copy_20261112/units` | prompt |
| resolution scan, version 2 (pT-ranked cap; 123 quantization scenarios) and its analysis `results/ptcap/` | `WDMac/…/spixbits/prompt_v2` | **prompt** |
| per-track scan with head inputs, version 1 and 2 | `…/internal_copy_20261112/ext`, `…/spixbits/ext_v2` | extended |
| deployed heads (heads_cmssw; CMSSW `head_*` columns) | `scratch_local/spixbits/cache/heads` | extended |
| heads retrained per detector scenario | `scratch_local/spixbits/heads_retrained` | extended |
| heads retrained per quantization scenario; `results/ptcap/heads_per_quantization_scenario.md` | `scratch_local/spixbits/heads_retrained_per_quantization` | extended |
| parametrization version 1 and 2 | `parametrization/`, `parametrization/v2/` | extended (v2's README says so) |
| **per-track scan with head inputs on the prompt collection** (65 quantization scenarios, no whole-sensor) | `WDMac/…/spixbits/prompt_tracks_v2` | **prompt** |
| **heads retrained per detector scenario on today's prompt tracks**, incl. the OT-only heads for IIII | `scratch_local/spixbits/heads_retrained_prompt` | **prompt** |
| **heads retrained per quantization scenario on prompt tracks** | `scratch_local/spixbits/heads_retrained_per_quantization_prompt` | **prompt** |
| **parametrization on the prompt collection** | `parametrization/prompt_v2/` | **prompt** |

Bold = made on 2026-11-13 for the prompt baseline; see RESUME.md for which of them are finished.

## The jet-tagger study (`eval_refitq/tagger_sp`)

| what | collection |
|---|---|
| every existing result (`WDMac/…/tagger_v5`, `tagger_slimtier`, `tagger_slimtier_charge`, `tagger_slimtier_sub800`) | extended: `L1puppiJetSC4NG` + `L1SC4NGJetCands` → `L1ExtPuppiCand` → `L1TSmartPixelsExtTrack` / `L1TExtTrack` |
| from 2026-11-13, with `TAGGER_SP_COLLECTION=prompt` | prompt: `L1puppiJetSC4` + `L1SC4JetCands` → `L1PuppiCand` → `L1TSmartPixelsTrack` / `L1TTrack`; outputs in `WDMac/…/tagger_slimtier_prompt/<quantization scenario>/` |

The default of the switch is the extended collection, so existing results reproduce (checked bit-equal on one jet
cache). Differences that matter for the tagger step:
- prompt jets and candidates are other objects than the NG ones (built from 189 instead of 267 tracks per event);
  a result on one chain is not comparable jet by jet with the other;
- the track-quality heads on the prompt chain are the Python heads retrained on prompt tracks, not CMSSW columns;
- no stock-tagger scores on the prompt jets.
