# SmartPixels quantization scenarios applied to today's tracks: parametrization on the prompt collection

Built 2026-11-13 (branch `spixbits` of ngtagger-train, commit 0a46dc2). Local only.

**Track collection: the prompt one (`L1TTrack` → `L1TSmartPixelsTrack`, the 5-parameter prompt fit), the baseline
(physicist, 2026-11-13).** The same method, files and helper as `../v2/` (extended collection, beyond baseline): read
`../v2/README.md` for the model, the usage and what it cannot carry. This file lists what differs and the closure.

## What differs from `../v2/`

- Fitted on the prompt per-track scan (`WDMac/…/spixbits/prompt_tracks_v2`; canon_v5 TTbar files 5, 7, 8, 9, 10; 500
  events and 94,708 prompt tracks per detector scenario).
- **64 quantization scenarios**: version 2's list without the whole-sensor scenario (left out by ruling).
- **Head sets** (no CMSSW-deployed heads exist on the prompt collection):
  - `heads/detector/` — retrained per detector scenario on today's prompt tracks with the full sample (conifer JSON;
    includes `SmartPixels/IIII/all/`, the OT-only heads of the detector scenario without SmartPixels layers);
    `SA.load_heads("heads/detector", "AAAA")`. These also give "today's clean margin", one of the quantities the tables are binned in: pass
    `clean_margin` = their clean output on today's inputs.
  - `heads/per_quantization/<quantization scenario>_<detector scenario>.npz` — retrained on that quantization
    scenario's prompt tracks (five files, 338 training events), and `implemented_now_<detector scenario>.npz`, the
    five-file reference; `SA.load_heads_npz(...)`.
  - `heads/per_quantization_enlarged/` — the same for the first-pass quantization scenarios (4/4/4/4, 6/6/0/4,
    6/6/2/2, network float, "unquantized, no cluster limit") on the enlarged sample (844 training events). See RESUME.md for
    whether that job has finished.
- `puppi_dxy_lut_prompt.json` — the trigger chain's code of the PUPPI candidate's dxy as a function of the track's
  d0, measured on the slim tier's prompt chain; used by the jet-tagger study to re-derive the candidate's dxy from a
  shifted track (`eval_refitq/tagger_sp/quant_shift.py`).

## Closure (cross-fit by event; 500 events; the checks and tolerances of version 2)

| check | AAAA | AAAI | IAAA |
|---|---|---|---|
| classifier on the tagger's track inputs, per-detector-scenario heads: 4/4/4/4 · 6/6/0/4 · 8/8/0/0 · network float (tolerance) | 0.587 · 0.536 · 0.523 · **0.530** (0.624 · 0.617 · 0.624 · 0.528) | 0.577 · 0.538 · 0.523 · **0.534** (0.624 · 0.617 · 0.624 · 0.529) | 0.597 · 0.538 · 0.520 · 0.518 (0.623 · 0.595 · 0.621 · 0.530) |
| … with the per-quantization-scenario heads, on the 122 events they did not train on | 0.564 · 0.516 · 0.509 · 0.513 (0.623 · 0.615 · 0.544 · 0.529) | 0.549 · 0.517 · 0.514 · 0.518 (0.624 · 0.615 · 0.539 · 0.522) | 0.573 · 0.523 · 0.517 · 0.508 (0.623 · 0.591 · 0.535 · 0.522) |
| classifier on the four parameters only | 0.514 · 0.507 · 0.508 · 0.507 (pass) | 0.514 · 0.508 · 0.510 · 0.509 (pass) | 0.522 · 0.505 · 0.505 · 0.505 (pass) |
| d0 / z0 68 % width per resolution bin (6 bins of \|η\| × pT, × 2 parameters × 64 quantization scenarios = 768): passing | 724 (94 %) | 721 (94 %) | 683 (89 %) |
| … emulated within 5 % / 10 % of the real scenario | 88 % / 98 % | 85 % / 98 % | 90 % / 99 % |
| … median (emulated − real) / real; largest | +1.4 %; 13 % | +1.0 %; 16 % | +1.5 %; 16 % |
| prompt share beyond 3 σ (256 checks): passing | 256 | 256 | 255 |
| prompt efficiency at fixed b/c efficiency, share with \|d0\|/σ > 3 (256): passing | 228 | 250 | 252 |
| quantization scenarios with every check passing | 25 of 64 | 30 of 64 | 9 of 64 |
| share of tracks in the hit-choice part, real / emulated, 4/4/4/4 | 0.147 / 0.143 | 0.151 / 0.148 | 0.111 / 0.111 |

Reading:
- **The joint test passes** for 4/4/4/4, 6/6/0/4 and 8/8/0/0 in all three detector scenarios with either head set;
  network float misses its (tightest) tolerance by 0.002 in AAAA and 0.005 in AAAI with the per-detector-scenario
  heads on all events, and passes on the test events with the per-quantization-scenario heads.
- Widths are 1.0–1.5 % too wide in the median (the accepted kind) and no resolution bin is off by more than 16 % (the extended
  collection had bins off by up to 37 %). By the letter most quantization scenarios still have one failing resolution
  bin at the 2 % floor.
- With every emulated column given to the classifier (not what the tagger reads, not a gate) it separates at
  0.60–0.70 for 4/4/4/4, 6/6/0/4 and network float, and completely (1.00) at 8/8/0/0: there the real scenario's angle
  inputs are exactly "missing" and the emulated ones are draws around it. The tagger reads none of those columns
  directly; the head outputs built from them pass.
- Tracks sharing a jet change clusters together 1.7–2.1 times more often than independent tracks would (real);
  emulated 1.4–1.7: jet-level spreads are somewhat too small.
- Helper against the fit code (`export_summary_<detector scenario>.json`, 20,000 tracks, four scenarios each):
  parameters within 6e-7 of today's σ, no head output differing by more than 0.01.
- In-sample: the tables are fitted on the 500 events the closure cross-fits; the model's design was made on the
  extended collection, not tuned here.

## The quantization scenarios of the jet-tagger first pass

Closure of the prompt parametrization for the first-pass quantization scenarios ("unquantized, no cluster limit" is today's tracks and needs no
emulation). Classifier = real quantization scenario against its emulation on the tagger's
track inputs, with that scenario's enlarged-sample heads (the first pass's head set), on the 122 test events of the
five scan files / on all 500 events; tolerance in brackets; 0.5 = cannot tell.

| quantization scenario | AAAA | AAAI | IAAA | resolution bins, tail and end-to-end checks beyond tolerance (emulated against real) |
|---|---|---|---|---|
| 4/4/4/4 | 0.565 / 0.591 (0.624) | 0.553 / 0.574 (0.624) | 0.570 / 0.592 (0.623) | none in any detector scenario |
| 6/6/0/4 | 0.517 / 0.531 (0.615 / 0.617) | 0.514 / 0.536 (0.615 / 0.616) | 0.517 / 0.538 (0.591 / 0.595) | IAAA: z0, \|η\| 1.1–1.8, pT 2–5 GeV: 267.8 against 260.4 µm (+2.9 %; tolerance 5.4 µm); z0, \|η\| 1.8–2.4, pT 2–5 GeV: 688.0 against 656.7 µm (+4.8 %; tolerance 19.9 µm) |
| 6/6/2/2 | 0.516 / 0.533 (0.615 / 0.617) | 0.523 / 0.542 (0.615 / 0.616) | 0.520 / 0.539 (0.590 / 0.595) | AAAI: d0, \|η\| < 1.1, pT ≥ 5 GeV: 29.1 against 25.8 µm (+12.7 %; tolerance 2.9 µm); z0, \|η\| 1.1–1.8, pT ≥ 5 GeV: 66.7 against 58.0 µm (+15.0 %; tolerance 6.1 µm). IAAA: z0, \|η\| 1.1–1.8, pT 2–5 GeV: 268.5 against 261.5 µm (+2.7 %); z0, \|η\| 1.8–2.4, pT 2–5 GeV: 693.7 against 663.2 µm (+4.6 %) |
| 5/5/3/3 | 0.532 / 0.552 (0.622 / 0.623) | 0.531 / 0.561 (0.623) | 0.541 / 0.569 (0.615 / 0.617) | IAAA: d0, \|η\| 1.8–2.4, pT 2–5 GeV: 195.8 against 186.5 µm (+5.0 %; tolerance 7.6 µm). None in AAAA or AAAI |
| network float | 0.516 / 0.523 (0.529 / 0.538) | 0.516 / 0.527 (0.523 / 0.533) | 0.509 / 0.519 (0.523 / 0.534) | AAAA: prompt share with \|d0\|/σ > 3: 0.0788 against 0.0813 (tolerance 0.0022). AAAI: d0, \|η\| < 1.1, pT ≥ 5 GeV: 16.5 against 15.5 µm (+6.5 %); d0, \|η\| 1.8–2.4, pT 2–5 GeV: 71.2 against 69.3 µm (+2.8 %). IAAA: d0, \|η\| < 1.1, pT ≥ 5 GeV: 29.6 against 27.5 µm (+7.8 %); z0, \|η\| 1.8–2.4, pT 2–5 GeV: 669.0 against 643.8 µm (+3.9 %) |

- **All five pass the joint classifier test in all three detector scenarios with the heads the first pass uses**
  (with the per-detector-scenario heads on all events, network float misses by 0.002 in AAAA and 0.005 in AAAI; table
  above).
- **6/6/2/2 passes the classifier test clearly** (0.52–0.54 against 0.59–0.62) but has the two largest width misses
  of the first pass, both in AAAI at pT ≥ 5 GeV: the emulation is 13 % too wide in d0 in the barrel and 15 % too wide
  in z0 at |η| 1.1–1.8. A tagger trained on the emulated 6/6/2/2 in AAAI therefore sees high-pT tracks somewhat worse
  than the real scenario would deliver: its result there is a slightly pessimistic estimate, by an amount smaller
  than the scenario's own change from today in those bins (real 25.8 µm against 14.1 µm today in that d0 bin). It is kept
  in the first pass with this caveat, and 5/5/3/3 (no failing resolution bin in AAAA or AAAI, one in IAAA) runs
  beside it, as the physicist ruled ("both").
- Every failing resolution bin is on the "too wide" side, except the one end-to-end entry of network float.

## Files

| file | content |
|---|---|
| `spixbits_<detector scenario>.json.gz` | correctionlib: draws, share of the hit-choice part, precision-part noise |
| `spixbits_<detector scenario>_maps.npz` | tree maps (covariance, head inputs), donor pool (about 120 MB each) |
| `heads/detector/`, `heads/per_quantization/`, `heads/per_quantization_enlarged/` | head models (above) |
| `puppi_dxy_lut_prompt.json` | candidate dxy code (above) |
| `spixbits_apply.py` | reference helper (the same as in `../v2/`) |
| `export_summary_<detector scenario>.json`, `checks/` | hashes and helper check; closure per detector scenario, its summary, the closure with per-quantization-scenario heads |

## Displacement heads (added 2026-11-14)

- `heads/displacement_v2/<detector scenario>/<window>/{classes.json, shape.json}` and `displacement.py`: the second
  version (classes by crossed active surfaces; class probabilities → production-radius range), "unquantized, no cluster limit",
  AAAA / AAAI / IAAA; none for IIII. The tagger study imports `displacement.py` from its code tree and requires it to
  be this very file (sha check); a jet cache built with these heads names the models and this file in its key, so a
  change here rebuilds those caches. Results: `results/displacement/displacement_heads_v2.md`.
- `heads/displacement/`: the first version (five classes by fixed radius and a regression of ln r), kept as it was
  used for `results/displacement/displacement_heads.md`; the present code no longer reads it for the tagger.
