# Run sheet: jet-tagger retraining with tracks shifted by a quantization scenario (prompt collection)

2026-11-13, updated after the physicist's rulings of 21:10. **The first pass was launched at 23:14 local** (driver
`eval_refitq/tagger_sp/first_pass.sh`; log `~/smartpixels/scratch_local/spixbits/logs/tagger_first_pass.log`). Branch
`spixbits` of `~/smartpixels/ngtagger-train-spixbits`; the main tree is not touched. RESUME.md has the live state.

Words used here:
- *detector scenario* = IIII (no SmartPixels layers, the common reference), AAAA, AAAI, IAAA;
- *quantization scenario* = a choice of bits for the SmartPixels cluster outputs x / y / α / β;
- *a tagger training* = one detector scenario with one set of tagger inputs: candidates only; candidates + track
  quantities; candidates + track quantities + track-quality heads. Four detector scenarios × three input sets = 12
  tagger trainings per run; each is trained several times with different seeds (*trials*).
- *resolution bins* = the six |η| × pT bins in which the parametrization's d0 and z0 widths are checked.

## Rulings in force (physicist, 2026-11-13)

- The prompt collection is the baseline; the extended one is a labelled beyond-baseline variant.
- First pass: 6/6/2/2 (with its caveat) **and** 5/5/3/3 ("both").
- Tracks shifted one by one by the parametrization: "acceptable".
- Working point: "use the 10% fake rate, from the retrained set, not carried over from another" (below).
- H→ττ in the tagger sample: "not sure" — left out of the first pass; open.
- Candidates' dxy and z0 re-derived from the shifted track or left as today: not yet ruled; the pass uses re-derived
  (the left-as-today form can be added later as a control without redoing anything).

## What a run is

One run = one quantization scenario, in its own folder
`/Volumes/WDMac/smartpixels_scratch/tagger_slimtier_prompt/<quantization scenario>[_<head set>][_reencoded]/`.

- **Sample:** the grid slim tagger tier, TTbar, prompt chain (`L1puppiJetSC4` + `L1SC4JetCands` → `L1PuppiCand` →
  `L1TSmartPixelsTrack` / `L1TTrack`). 87–90 files of 100 events per detector scenario; **8,500 events common to the
  four**, split by event identity: about 1,700 test events, 10 % of the rest for validation. About 650 labelled jets
  per file, so about **57,000 labelled jets per detector scenario** before the acceptance cut (pT > 15 GeV,
  |η| < 2.4). TTbar only, so the two τ classes are thin.
- **What is shifted** per constituent track of AAAA / AAAI / IAAA, through the prompt parametrization
  (`parametrization/prompt_v2/`): 1/R, tanL, z0, d0; σ(d0), σ(z0); accepted inner-tracker hits; the six
  track-quality head outputs (the real head models on the emulated head inputs); and the PUPPI candidate's own dxy
  and z0, re-derived from the shifted track with the trigger chain's own encoding (on today's tracks this
  reproduces the stored values for all 18,983 constituents with a track checked; in the 4/4/4/4 dry run the dxy code
  changes for 41–50 % of them and the z0 code for 16–21 %).
- **What is not shifted** (for the physicist to weigh): which candidates and jets exist, their pT / η / φ, the PUPPI
  weights, the primary vertex, the OT track's own χ² and trkMVA1. IIII is never shifted.
- **Track-quality heads** evaluated on the shifted inputs:
  - a quantization scenario uses the heads retrained on its own prompt tracks, on the enlarged sample (canon_v5
    TTbar files 1–3, 5, 7–10 and seven H→ττ files: 844 training events) — head set `quantization_enlarged`;
  - "unquantized, no cluster limit", the reference, uses the heads trained the same way on today's tracks of the same events —
    `reference_enlarged`;
  - a second "unquantized, no cluster limit" run uses the heads retrained per detector scenario from the nano's own columns on the
    same files (`detector`): a check of the replay-built heads;
  - five-file head sets (`quantization`, `reference`; 338 training events) exist for all 64 sub-area quantization
    scenarios and are not used in the first pass. Enlarged heads exist for 4/4/4/4, 6/6/0/4, 6/6/2/2, 5/5/3/3 and
    network float only (about 10 minutes of lane time per further quantization scenario);
  - IIII always uses its OT-only heads (full sample, from the nano's columns).
- The parametrization itself is fitted on the five scan files (500 events).

## Working point

On the prompt jets there are no stock-tagger scores, so there is no "menu" working point and nothing is carried over
from the extended collection. For every tagger training, in that run:
- **the threshold** on the discriminant is the value at which exactly 10 % (and, as a second, statistically weak
  point, 1 %) of that tagger's own background test jets in acceptance pass (ties split) — background = light-quark
  and gluon jets for b and c tagging; recomputed in every bootstrap replicate of the test events;
- **the efficiency** is the fraction of signal test jets of the same test events above that threshold.
  So threshold and efficiency come from the same run's retrained tagger and the same about 1,700 test events,
  on different jets (background sets it, signal is counted).
- **The trial screen** (which trials of a tagger training are kept) runs on the validation jets: a trial is dropped
  if its 10 % or 1 % threshold sits on a block of identical outputs, or if its validation loss or b-against-light
  AUC is an outlier. The best three kept trials are averaged ("deployed").
Check made before launch: the changed analysis reproduces the stored summary of the extended-collection study
exactly, and, run on that study's taggers without stock scores, completes and gives the same 10 % numbers.

## The first pass: seven runs, in this order

| # | quantization scenario | heads | tagger trainings run / taken from an earlier run | scaled wall time |
|---|---|---|---|---|
| 1 | "unquantized, no cluster limit" | `reference_enlarged` | 12 / 0 | about 2.5 h |
| 2 | "unquantized, no cluster limit" | `detector` | 3 (the three with heads in AAAA, AAAI, IAAA) / 9 (IIII, and the two input sets without heads, which cannot depend on the heads) | about 1 h |
| 3 | 4/4/4/4 | `quantization_enlarged` | 9 (AAAA, AAAI, IAAA × three input sets) / 3 (IIII) | about 2.4 h |
| 4 | 6/6/0/4 | `quantization_enlarged` | 9 / 3 | about 2.4 h |
| 5 | 6/6/2/2 | `quantization_enlarged` | 9 / 3 | about 2.4 h |
| 6 | 5/5/3/3 | `quantization_enlarged` | 9 / 3 | about 2.4 h |
| 7 | network float | `quantization_enlarged` | 9 / 3 | about 2.4 h |

About 15.5 h in a row. Times are scaled from the extended-collection run of 2026-10-26 (12 tagger trainings with
6 + 6 trials in 82 minutes after a 9-minute input build, four at a time) to 10 + 10 trials; the shifted input build
is measured (8 s per file, about 40 minutes per run). **The first run's measured time replaces these estimates**
(RESUME.md). Disk: about 0.2 GB per run on WDMac; nothing large on the internal disk. Memory: four training
processes of 1–2 GB.

What the driver does: each run goes through the heavy lane (`ops/spheavy`, frozen code copy, whole `eval_refitq`
tree), one after the other; a finished run is skipped on a restart. If WDMac or the SD card disappears it waits and
starts the same run again (finished jet caches and finished trials are reused: at most the trials in flight are
lost, well under 1 h). It stops, without working around it, if the internal disk has less than 12 GB free, if a run
fails six times, or if a tagger training has no kept trial after the 10 further trials. Docker: the lane's normal
check when `docker ps` connects, `--no-docker-check` when the daemon is not running (standing rule); the log says
which for every run.

Restart of the whole pass (skips finished runs):
```
cd ~/smartpixels/ngtagger-train-spixbits && nohup bash eval_refitq/tagger_sp/first_pass.sh > /dev/null 2>&1 &
```
One run by hand (arguments: phase `build` | `train` | `all`, quantization scenario, head set, candidates
`reencoded` | `today`):
```
cd ~/smartpixels/ngtagger-train-spixbits && nohup ~/smartpixels/ngtagger-train/ops/spheavy run --name tagger-prompt-alloc_4444 --kind tagger --frozen --repo ~/smartpixels/ngtagger-train-spixbits --python ~/smartpixels/ngtagger-train/.pixi/envs/default/bin/python --tree eval_refitq --on-busy wait --prereg "<what is run and what is expected>" -- bash eval_refitq/tagger_sp/run_prompt_quant.sh all alloc_4444 quantization_enlarged reencoded >> /Volumes/WDMac/smartpixels_scratch/tagger_slimtier_prompt/lane_alloc_4444.log 2>&1 &
```
Results per run: `<folder>/results_ttbar/` (`summary.json`, `selection.json`, `tagger_sp.pdf`); log
`<folder>/logs/run.log` (ends with `end rc=N`).

Second pass, if the first shows a dependence on bits: y at 5, 6, 7 bits from the 4/4/4/4 floor (the d0 lever), 8/8/0/0
(positions only), 4/4/4/4 with the `detector` heads (what retraining the heads per quantization scenario buys the
tagger), and the candidates-left-as-today control.

## How well the first-pass quantization scenarios are emulated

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

## Open points for the physicist

1. **Candidates' dxy and z0: re-derived from the shifted track (used in the pass) or left as today.** Left as
   today, the tagger still sees today's d0 through the candidate's coarse dxy code (correlation 0.93 with |d0|); then
   the candidates-only tagger training cannot depend on the quantization scenario and only 6 instead of 9 tagger
   trainings are run per quantization scenario (about 1.9 h instead of 2.4 h).
2. **H→ττ in the tagger sample** ("not sure"): it exists only in the canon_v5 / canon_v4 files (350 events per detector
   scenario); the prompt switch is wired for the slim tier (TTbar) only.
3. **Files 1 and 2 in the enlarged heads sample** are the cluster CNN's training files: clusters without angle truth
   keep the CNN stand-in's angles, which are in-sample there. The per-detector-scenario heads have the same feature,
   and no head is tested on those two files.
4. **Jet-level spread** (ruled acceptable): tracks of one jet change clusters together 1.7–2.1 times more often than
   independent tracks in the real quantization scenario, 1.4–1.7 times in the emulation.
