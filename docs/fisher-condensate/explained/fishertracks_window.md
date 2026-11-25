# fisherTracks: a z0 window around the GTT primary vertex

2026-11-21, CST. Python only, on the study tier (D121, 200 pileup; TTbar files 1, 2, 3, 5, 7, 8, 9, 10 and H→ττ files
1-5, 7, 8; TTbar files 4 and 6 not read). The vertex is always the GTT primary vertex built from OT tracks (the IIII
files). Code: `~/smartpixels/scratch_local/fisher_condensate/` (`window_study.py`, `hw_estimate.py`, `jets_region.py`,
`train_track.py --window gtt2`). SmartPixels angles are placeholders and the cluster network is a stand-in: nothing here
is a statement about the sensor.

## The answer first

- **Window chosen:** |z0 − z_vertex| below twice the GTT track-vertex association cuts, by |η|: 0.74 / 1.00 / 1.20 /
  1.50 / 2.00 / 3.20 cm. The association cuts themselves (0.37 ... 1.60 cm) are looked up in CMSSW.
  The end-to-end vertexing association network could not be reproduced in Python without the network file and a
  TensorFlow runtime (section 1).
- **What it removes (measured):** about two thirds of the tracks.
  - TTbar: 32.6 % of OT tracks per event are inside on average (median 32.9 %, 16-84 % of events 23-42 %, all events
    10-61 %).
  - H→ττ: 28.1 % (19-36 %).
  This is inside the 20-90 % reduction the physicist expected.
- **What it loses (measured, truth as labels only):**
  - TTbar: 4.0 % of the hard-interaction tracks, 2.8 % of the b/c-hadron daughters, 7.3 % of the displaced
    hard-interaction tracks (produced beyond 0.1 cm).
  - In the 97 % of TTbar events whose vertex is within 1 cm of the generator vertex, the hard-interaction loss is
    2.9 %. In the other 21 of 800 events it is 89 %: when the vertex is wrong, the window is in the wrong place.
  - H→ττ (vertex more than 1 cm off in 48 of 350 events): 10.0 % of hard-interaction tracks, 2.9 % in the good-vertex
    events.
- **Per track-finding processor (measured, TTbar):** the window leaves 6.8 tracks per event on average (of 20.8), 21 at
  the 99 % point, 27 at 99.9 %, 42 at most.
  - A truncation at 32 tracks per processor per event would have cut 0.01 % of processor-events (0.02 % of in-window
    tracks); at 24, 0.25 % (0.14 %).
- **Hardware (estimated):** sized at 32 tracks per processor per event instead of the link capacity of 208, the
  network fed OT track + vertex + clusters with 25k multiplications per track (49k at 27 cluster slots) needs about
  14,600 DSPs.
  - That misses one VP1802-class device by a factor 1.02, and fits in four (0.26).
  - At 24 tracks it fits one (0.77).
  - The 56k network misses one device by 2.6 and fits four (0.66).
  - The 1.1M network misses by 70.
- **Retraining with the OT-only vertex inside the window (measured; section 4):** not yet a clean answer.
  - **Training budget:** the windowed trainings ran the same 30 epochs over a third of the tracks, so they got a third
    of the optimizer steps of the old ones.
  - **Network fed the refit's outputs:** the shortfall decided its result. Its heavy-flavour output fell from 0.831 to
    0.676 (AUC). At equal steps it is back to 0.821; with the OT-only vertex on all tracks, 0.827. The vertex change
    alone therefore costs it almost nothing.
  - **The 1.1M network, rerun at equal optimizer steps (1 trial per fold):** it closes about half of the gap.
    - Prompt z0: old 148 µm; under-trained 221 µm; at equal steps 187 µm.
    - b/c-daughter d0: 31 / 40 / 36 µm.
    - Jets: 0.813 / 0.793 / 0.804. The last is −0.010 ± 0.009 against the old network and +0.003 ± 0.010 against
      seedlessRefit with its own candidates and jets.
    - **What remains:** validation loss stopped improving after 52-68 of the 96 epochs, so the rest is not
      under-training. It comes from the smaller training set or the vertex change; the two are not separated.
  - **The reduced networks:** still under-trained (30 epochs); not rerun.
  - **Trial count:** it explains little. The first trial alone and the best of 3 differ by 14 µm in prompt z0 and by
    0.009 in jet b efficiency.

## 1. Window definition

**GTT track-vertex association cuts** (looked up, read-only, CMSSW_20_1_0_pre1 work area):
- **The default cuts:** `L1Trigger/L1TTrackMatch/python/l1tTrackVertexAssociationProducer_cfi.py`, lines 15-16:
  `deltaZMaxEtaBounds = (0.0, 0.7, 1.0, 1.2, 1.6, 2.0, 2.4)` and `deltaZMax = (0.37, 0.50, 0.60, 0.75, 1.00, 1.60)` cm.
  The cut is |z_vertex − z0_track| ≤ deltaZMax of the track's |η| bin; the bin index is capped at the last value, so
  the last value also applies beyond 2.4 (`plugins/L1TrackVertexAssociationProducer.cc`, lines 106-118).
- **Other configurations in the same file:**
  - the jets' copy: 0.55 cm for every |η| (lines 56-57);
  - the extended (displaced) collection: 3.0 cm (lines 44-45, override 3.0 at line 47);
  - its jets' copy: 5.0 cm (lines 67-68).
- **Firmware limit:** 94 GTT tracks considered for the association (`fwNTrackSetsTVA`, line 21).
- **The vertex in our files:** `L1PV_z0` is the first vertex of `l1tVertexFinderEmulator`, "L1VerticesEmulation"
  (`DPGAnalysis/Phase2L1TNanoAOD/python/l1tPh2Nanotables_cff.py`, lines 6-10 and 154-157). Its algorithm is
  fastHisto, with a histogram of 0.15991504 cm bins from −20.47 to 20.47 cm (`L1Trigger/VertexFinder/python/
  l1tVertexProducer_cfi.py`, line 56).

**End-to-end vertexing association network** (looked up; used here only to judge whether it can be reproduced offline):
- **Configuration:** `l1tTrackVertexNNAssociationProducer` (cfi lines 25-34): `useAssociationNetwork = True`, threshold
  0.1 on the sigmoid of the output, graph `L1Trigger/L1TTrackMatch/data/NNVtx_AssociationModelGraph.pb`.
- **Inputs:** four per track (`L1TrackVertexAssociationProducer.cc`, lines 166-213):
  - pT from the track word's curvature bits;
  - the MVA quality bits;
  - a z0-resolution feature looked up from the track's tan λ in a 127-bin table (cfi lines 32-33), divided by 16;
  - |Δz| between track and vertex, counted in fastHisto bins.
- **Can it be reproduced in Python from stored columns? Not without extra pieces:**
  - **The inputs:** they can be rebuilt from the nano. `L1TTrack` stores pt / rInv, the MVA quality word, tan λ and z0,
    and the vertex z is stored.
  - **Missing piece 1, the network file:** the weights are in cms-data. They are not in the local CMSSW work area,
    and I did not fetch them (nothing remote).
  - **Missing piece 2, a runtime:** none of our Python environments has TensorFlow, and there is no GraphDef reader.
  - **Missing piece 3, the outputs in the files:** the producer is not part of our nano production.
  - **What would be needed:** the .pb file and a TensorFlow (or ONNX-converted) evaluation in Python. Or, the CMSSW
    route: run `l1tTrackVertexNNAssociationProducer` in the production and write its per-track decision to the nano.
  - Either would let the window be set from the tracks the network associates, instead of from the cuts.
- **Therefore:** the window here is built from the association cuts. I measured three choices: the cuts (here
  "1 ×"), twice the cuts ("2 ×"), and 3 cm flat (the extended collection's cut).
- **My choice for training:** 2 ×. It loses about 3 % of the hard-interaction tracks in good-vertex events, against
  6 % at 1 ×, and keeps a third of the tracks.

## 2. Measurements (measured; study tier; OT-only vertex)

**Share of OT tracks inside the window, per event.**

| window | sample | mean | median | 16-84 % of events | lowest / highest event | tracks per event: all → inside |
|---|---|---|---|---|---|---|
| 1 × cuts | TTbar | 23.6 % | 23.4 % | 16.4-30.5 % | 7.5 % / 46.3 % | 187 → 44.0 |
| 2 × cuts | TTbar | 32.6 % | 32.9 % | 23.2-41.5 % | 10.2 % / 61.1 % | 187 → 60.9 |
| 3 cm | TTbar | 47.2 % | 48.8 % | 33.8-60.0 % | 11.4 % / 79.9 % | 187 → 88.3 |
| 1 × cuts | H→ττ | 18.1 % | 18.1 % | 12.5-23.4 % | 2.6 % / 33.9 % | 174 → 31.3 |
| 2 × cuts | H→ττ | 28.1 % | 28.8 % | 19.3-35.7 % | 3.0 % / 53.9 % | 174 → 48.7 |
| 3 cm | H→ττ | 44.1 % | 46.1 % | 29.0-56.0 % | 6.1 % / 71.4 % | 174 → 76.5 |

**Tracks inside the window per track-finding processor per event.** The 9 phi sectors are 40° bins of the track φ0,
the first starting at −20°: an assumption for the processing nonants, which are shifted by half a nonant against the
detector nonants.

| window | sample | mean | 99 % | 99.9 % | max | all tracks: mean / 99.9 % / max |
|---|---|---|---|---|---|---|
| 1 × cuts | TTbar | 4.9 | 17 | 22 | 31 | 20.8 / 53 / 59 |
| 2 × cuts | TTbar | 6.8 | 21 | 27 | 42 | 20.8 / 53 / 59 |
| 3 cm | TTbar | 9.8 | 25 | 34 | 46 | 20.8 / 53 / 59 |
| 1 × cuts | H→ττ | 3.5 | 12 | 17 | 22 | 19.3 / 43 / 50 |
| 2 × cuts | H→ττ | 5.4 | 16 | 22 | 27 | 19.3 / 43 / 50 |
| 3 cm | H→ττ | 8.5 | 20 | 27 | 33 | 19.3 / 43 / 50 |

**What the window loses** (share of each kind of matched track that falls outside; truth as labels only):

| window | sample | hard-interaction tracks | b/c-hadron daughters | displaced hard-interaction tracks (> 0.1 cm) | hard-interaction, good-vertex events | b/c daughters, good-vertex events | hard-interaction, wrong-vertex events (> 1 cm) |
|---|---|---|---|---|---|---|---|
| 1 × cuts | TTbar | 7.0 % | 4.9 % | 12.6 % | 5.8 % | 3.5 % | 97 % (21 events) |
| 2 × cuts | TTbar | 4.0 % | 2.8 % | 7.3 % | 2.9 % | 1.6 % | 89 % |
| 3 cm | TTbar | 2.5 % | 1.8 % | 4.3 % | 1.5 % | 0.8 % | 76 % |
| 1 × cuts | H→ττ | 14.9 % | 20.7 % | 21.6 % | 7.3 % | 8.0 % | 97 % (48 events) |
| 2 × cuts | H→ττ | 10.0 % | 15.4 % | 14.5 % | 2.9 % | 3.1 % | 87 % |
| 3 cm | H→ττ | 8.1 % | 11.2 % | 11.4 % | 2.1 % | 1.9 % | 73 % |

Reading:
- **The window's main cost is the events with a wrong vertex.** In those, every window of this kind loses the hard
  interaction. That loss is shared with everything else in the trigger that uses the GTT primary vertex. It is not
  specific to fisherTracks.
- **H→ττ loses more,** because its OT-only vertex is wrong more often (13.7 % of events).
- **Displaced tracks lose more than prompt ones** (7.3 % against 4.0 % at 2 ×): a track's z0 is less reliable when it
  does not come from the beam line.

## 3. Hardware with the window (estimated)

**Link capacity against windowed occupancy.**
- **Links:** they still deliver up to 2 × 104 tracks per processor every 450 ns. The window cannot change that, so
  any logic that touches every track (receiving it, computing |z0 − z_vertex|, and work done before the vertex arrives)
  must keep up with 1.93 tracks per clock at 240 MHz.
- **Behind the window:** only the network sees fewer tracks.
  - A design that sizes the network for N tracks per processor per event needs a buffer of the tracks that pass,
    filled in arrival order, and drops (truncates) the tracks beyond N.
  - With N = 32 (2 × cuts) that happened in 0.01 % of TTbar processor-events and never in H→ττ; with N = 24 in 0.25 %
    and 0.06 %.
  - Both are measured at 200 pileup on these samples only. Samples with more activity, or a higher pileup, would
    truncate more.
- **Waiting for the vertex:** the window needs the vertex, which arrives up to 1 µs after the tracks. The networks
  behind the window therefore start only when the vertex is there. What can run in that microsecond is in `cases.md`
  (fisherTracks).

DSPs = multiplications per track (at the provisioned cluster slots) × N / 108 (240 MHz); one multiplier per DSP per
clock; device capacities as in `hardware.md`.

| network | multiplications per track | N = 208 (link capacity): DSPs / one VP1802 | N = 32: DSPs / fraction of one VU13P / one VP1802 / four VP1802 | N = 24: DSPs / one VP1802 |
|---|---|---|---|---|
| Kalman refit as in seedlessRefit, 8 inner-tracker updates (estimate) | 824 | 1,587 / 0.11 | 244 / 0.02 / 0.02 / – | 183 / 0.01 |
| window search (estimate; all tracks, before the window, at link capacity) | 672 | 1,294 / 0.09 | – | – |
| OT track + vertex + clusters, 25k (49k at 27 slots) | 49,418 | 95,175 / 6.6 | 14,642 / 1.19 / **1.02** / 0.26 | 10,982 / 0.77 |
| OT track + vertex + clusters, 56k (128k at 27 slots) | 128,042 | 246,599 / 17.2 | 37,938 / 3.09 / **2.6** / 0.66 | 28,454 / 1.98 |
| OT track + vertex + clusters, 116k (233k at 27 slots) | 232,826 | 448,406 / 31.2 | 68,985 / 5.61 / **4.8** / 1.20 | 51,739 / 3.61 |
| OT track + vertex + clusters, 1.1M (3.4M at 52 slots) | 3,397,530 | 6.54 M / 456 | 1.01 M / 82 / **70** / 17.5 | 0.76 M / 52.6 |
| OT track + vertex + seedlessRefit outputs, 50k (on top of the refit) | 50,440 | 97,144 / 6.8 | 14,945 / 1.22 / 1.04 / 0.26 | 11,209 / 0.78 |
| OT track + vertex only, 47k | 46,930 | 90,384 / 6.3 | 13,905 / 1.13 / 0.97 / 0.24 | 10,429 / 0.73 |

Values above 1 mean "misses by that factor"; below 1, the fraction of the device used.

**Reading:**
- **What the window does:** it divides the network's arithmetic by 208 / 32 = 6.5. That brings the smallest network
  to the edge of one newer device, and into it at N = 24.
- **What it leaves:** the multiplications per track at fixed cluster slots, which only smaller networks or
  low-precision arithmetic reduce (`hardware.md`, section 6).

## 4. Retraining with the OT-only vertex inside the window

2026-11-21, 19:45-20:51 CST; equal-steps rerun of the 1.1M network 20:56-21:28 CST. AAAA, out of fold, the same 4
folds as before.

**Correction (21:30 CST): rows marked "under-trained" are not results to quote.**
- **The cause:** the windowed trainings ran the same 30 epochs as the old ones over a third of the tracks, so they got
  a third of the optimizer steps.
- **What was rerun at equal steps:** the 1.1M network (1 trial per fold, up to 96 epochs) and, as a diagnostic, the
  network fed the refit's outputs. Their rows are marked "equal steps".
- **Not rerun:** every other new row is under-trained. Evaluated on the same tracks for every
network: the 65,773 OT tracks inside the window (twice the GTT association cuts around the OT-only vertex) of the 1,150
events.

**Old and new.**
- **Old:** the networks of the first round. Their vertex input came from the AAAA files, built from seedlessRefit
  tracks. They were trained on all tracks.
- **New:** the vertex input is the OT-only GTT primary vertex, and they were trained and evaluated only inside the
  window. Inputs and sizes are otherwise unchanged.
- **Trial count:**
  - The old networks fed OT track + vertex (+ refit outputs, + clusters at 1.1M) had one trial per fold.
  - The new ones had three, and the trial with the best validation loss was kept.
  - The trial rule (non-finite, or more than 3 × max(MAD, 0.02) above the median) flagged one trial: the 1.1M
    network, fold 3, trial 1. It was not kept as the best, but it is included in the "trial 1" and "mean of 3" rows,
    as asked.
  - The reduced networks keep the best of 3 in both rounds.

### 4.1 The answer first

- **The 1.1M network at equal optimizer steps (the correction, measured):**

  | | prompt z0 | b/c-daughter d0 | heavy-flavour efficiency at 10 % | jet b efficiency |
  |---|---|---|---|---|
  | old | 148 µm | 31 µm | 0.650 | 0.813 |
  | new, under-trained (trial 1) | 221 µm | 40 µm | 0.609 | 0.793 |
  | new, equal steps (trial 1) | 187 µm | 36 µm | 0.629 | 0.804 |

  - **The remaining gap against old** (paired): +39 ± 1 µm in prompt z0, +4.9 ± 0.7 µm in b/c-daughter d0, −0.022 ±
    0.006 in heavy-flavour efficiency, and −0.010 ± 0.009 in jets.
  - **Against seedlessRefit** with its own candidates and jets (0.801 ± 0.013), the jets are at +0.003 ± 0.010.
  - **The rest is not under-training:** early stopping on the validation loss ended the runs at 52-68 of the 96
    epochs. The training loss kept falling well below the validation loss (fold 0 at epoch 60: −2.41 against −1.49;
    the old network on all tracks: −2.84 against −2.47), which is the sign of a training set too small for the
    network.
  - **A caveat:** the early stop came before the learning-rate schedule's final low phase, so this is not guaranteed
    to be the network's best either.
  - **Not separated:** the remaining gap comes from either the third of the training tracks or the vertex change (the
    old vertex, built from seedlessRefit tracks, carried inner-tracker information).

- **Is the rest of the comparison clean? Not yet.**
  - **Training budget:** the windowed trainings used the same 30 epochs, but over a third of the tracks. They
    therefore got a third of the optimizer steps of the old trainings (measured: 44k against 141k training tracks in
    fold 0).
  - **Where it decided the result:** for the network fed the refit's outputs. Its heavy-flavour output fell from AUC
    0.831 to 0.676 (−0.155 ± 0.004), although its own |d0|/σ(d0) still separates at 0.812.
  - **Two diagnostic trainings** (1 trial per fold each) recover it:
    - with equal steps inside the window (96 epochs): 0.821;
    - trained on all tracks with the OT-only vertex: 0.827, i.e. −0.004 ± 0.001 for the vertex change alone.
- **What the comparison can say now:**
  - **Network fed OT track + vertex only:** the OT-only vertex and the window improve prompt z0 (2730 → 2509 µm at
    trial 1, −221 ± 12) and hard interaction against pileup (0.915 → 0.920). Heavy flavour is unchanged (0.683 → 0.678).
  - **Network fed the refit's outputs:** d0 and z0 are unchanged within a few µm (b/c-daughter d0 23 → 21 µm, prompt
    z0 113 → 121 µm). The heavy-flavour drop is the training shortfall, as shown above.
  - **1.1M network fed OT track + vertex + clusters, under-trained (30 epochs; superseded by the equal-steps rerun
    above):** worse in every resolution (trial 1 against old):
    - b/c-daughter d0 31 → 40 µm (+9.7 ± 0.8);
    - displaced d0 184 → 257 µm;
    - prompt z0 148 → 221 µm (+72 ± 2).
    - Heavy flavour is slightly worse (AUC 0.844 → 0.830; efficiency at 10 % 0.650 → 0.609).
    - Three causes are not yet separated: fewer steps, a third of the training tracks, and the vertex change. The old
      vertex, built from seedlessRefit tracks, carried inner-tracker information into the network.
  - **The reduced networks (25k / 56k / 116k), under-trained (30 epochs, not rerun):** worse in the same way. Prompt z0
    is worse by 37-81 µm and heavy-flavour efficiency at 10 % by 0.04-0.10.
- **Trial selection is a small part:**
  - per track: the 1.1M network's best of 3 against its first trial is 207 against 221 µm in prompt z0 (the mean of 3:
    214; the spread of 3: 16 µm);
  - per jet: 0.784 against 0.793.
- **Against seedlessRefit as stored on the same tracks:**
  - **Network fed the refit's outputs (new):** within 1 µm of seedlessRefit in b/c-daughter d0 and 8 µm in prompt z0,
    and better in |d0|/σ(d0) heavy-flavour separation (0.813 against 0.788).
  - **1.1M network (new):** behind seedlessRefit by 17 µm in b/c-daughter d0 and 95 µm in prompt z0; equal in |d0|/σ(d0)
    separation (0.786 against 0.788).
- **Jets, IIII candidates with the per-track outputs attached at the tagger:**
  - **1.1M network:** 0.813 → 0.793 (first trial, under-trained; −0.021 ± 0.009), 0.784 (best of 3, under-trained;
    −0.030 ± 0.009), 0.804 (first trial at equal steps; −0.010 ± 0.009).
  - **Network fed the refit's outputs (under-trained; its jet input d0 / σ(d0) was not affected):** 0.781 → 0.835
    (first trial; +0.054 ± 0.008), above seedlessRefit with its own
    candidates and jets (0.801 ± 0.013). I cannot explain this rise from the per-track numbers: its heavy-flavour
    output got worse, while d0 / σ(d0) stayed the same.
  - The jet tagger's own trial-to-trial variation is about 0.02-0.03 (first round); it is not in the ± (bootstrap
    only).

### 4.2 Per track (measured; 65,773 in-window OT tracks, 1,150 events)

Rows "new" without "equal steps" are under-trained (30 epochs over a third of the tracks, a third of the optimizer
steps). Core widths in µm; "HF" = heavy-flavour daughters among hard-interaction tracks; "eff 10 %" = efficiency at 10 %
mistag of the network's heavy-flavour probability; "|d0|/σ" = the same separation by the estimate's own |d0|/σ(d0).

| network | row | b/c-daughter d0 | displaced d0 | prompt z0 | HF by |d0|/σ: AUC | HF: AUC | HF: eff 10 % | hard interaction vs pileup: AUC |
|---|---|---|---|---|---|---|---|---|
| OT track, as stored | – | 323 | 686 | 2,729 | 0.568 | – | – | – |
| seedlessRefit, as stored | – | 20 | 118 | 112 | 0.788 | – | – | – |
| fed OT track + vertex only, 47k | old (1 trial) | 194 | 598 | 2,730 | 0.588 | 0.683 | 0.275 | 0.915 |
| | new, trial 1 (under-trained) | 197 | 665 | 2,509 | 0.578 | 0.678 | 0.269 | 0.920 |
| | new, mean of 3 (under-trained) | 197 | 651 | 2,503 | 0.579 | 0.680 | 0.269 | 0.920 |
| | new, best of 3 (under-trained) | 197 | 643 | 2,499 | 0.578 | 0.681 | 0.272 | 0.921 |
| fed OT track + vertex + refit outputs, 50k | old (1 trial) | 23 | 124 | 113 | 0.819 | 0.831 | 0.613 | 0.947 |
| | new, trial 1 (under-trained) | 21 | 124 | 121 | 0.812 | 0.665 | 0.227 | 0.942 |
| | new, mean of 3 (under-trained) | 21 | 126 | 121 | 0.812 | 0.673 | 0.238 | 0.945 |
| | new, best of 3 (under-trained) | 21 | 124 | 120 | 0.813 | 0.676 | 0.243 | 0.947 |
| | **new, equal steps (96 epochs), trial 1** | 23 | 128 | 117 | 0.812 | 0.821 | 0.596 | 0.952 |
| | diagnostic: all tracks, OT-only vertex, 30 epochs, 1 trial | 23 | 123 | 114 | 0.819 | 0.827 | 0.599 | 0.946 |
| fed OT track + vertex + clusters, 1.1M | old (1 trial) | 31 | 184 | 148 | 0.805 | 0.844 | 0.650 | 0.926 |
| | new, trial 1 (under-trained) | 40 | 257 | 221 | 0.781 | 0.830 | 0.609 | 0.949 |
| | new, mean of 3 (under-trained) | 39 | 248 | 214 | 0.784 | 0.830 | 0.613 | 0.939 |
| | new, best of 3 (under-trained) | 37 | 239 | 207 | 0.786 | 0.831 | 0.616 | 0.931 |
| | **new, equal steps (up to 96 epochs; stopped at 52-68), trial 1** | 36 | 232 | 187 | 0.788 | 0.830 | 0.629 | 0.951 |
| fed OT track + vertex + clusters, 116k | old (best of 3) | 44 | 267 | 191 | 0.773 | 0.806 | 0.554 | 0.920 |
| | new (best of 3; under-trained) | 57 | 376 | 229 | 0.749 | 0.767 | 0.458 | 0.925 |
| fed OT track + vertex + clusters, 56k | old (best of 3) | 60 | 328 | 228 | 0.759 | 0.801 | 0.536 | 0.905 |
| | new (best of 3; under-trained) | 74 | 512 | 310 | 0.740 | 0.772 | 0.462 | 0.904 |
| fed OT track + vertex + clusters, 25k | old (best of 3) | 103 | 538 | 266 | 0.687 | 0.765 | 0.433 | 0.902 |
| | new (best of 3; under-trained) | 101 | 592 | 334 | 0.676 | 0.744 | 0.395 | 0.904 |

Paired differences (event bootstrap, 50 replicates; sd of the difference), at equal trial count (new trial 1 − old):

| network | b/c-daughter d0 (µm) | prompt z0 (µm) | HF: AUC | HF: eff 10 % | hard vs pileup: AUC |
|---|---|---|---|---|---|
| fed OT track + vertex only | +3.4 ± 2.7 | −221 ± 12 | −0.004 ± 0.002 | −0.007 ± 0.006 | +0.004 ± 0.002 |
| fed OT track + vertex + refit outputs | −2.4 ± 0.6 | +7.9 ± 0.6 | −0.166 ± 0.004 | −0.386 ± 0.009 | −0.005 ± 0.002 |
| fed OT track + vertex + clusters, 1.1M (under-trained) | +9.7 ± 0.8 | +72 ± 2 | −0.014 ± 0.002 | −0.041 ± 0.006 | +0.023 ± 0.002 |
| **fed OT track + vertex + clusters, 1.1M, equal steps** | +4.9 ± 0.7 | +39 ± 1 | −0.015 ± 0.002 | −0.022 ± 0.006 | +0.025 ± 0.002 |
| fed OT track + vertex + refit outputs, equal steps (diagnostic, against old) | −0.4 ± 0.3 | +3.9 ± 0.5 | −0.010 ± 0.003 | −0.017 ± 0.005 | +0.004 ± 0.002 |

For the reduced networks (best of 3 in both rounds; new − old):
- 116k: b/c d0 +13.8 ± 1.3 µm, prompt z0 +37 ± 2 µm, HF efficiency −0.096 ± 0.007;
- 56k: +14.5 ± 1.5 µm, +81 ± 2 µm, −0.074 ± 0.006;
- 25k: −1.2 ± 2.1 µm, +68 ± 2 µm, −0.038 ± 0.007.

New best of 3 against seedlessRefit as stored on the same tracks:
- **Network fed the refit's outputs:** b/c d0 +0.7 ± 0.3 µm, prompt z0 +8.0 ± 0.7 µm, |d0|/σ separation
  +0.026 ± 0.003.
- **1.1M network:** +16.9 ± 1.0 µm, +95 ± 2 µm, −0.002 ± 0.005.

### 4.3 Per jet (measured)

IIII jets and PUPPI candidates (OT-only, as today). The per-track outputs are attached at the tagger. Tracks outside
the window (0.2 % of the jet constituents with a track) carry their OT values and a flag. The same Deep Sets tagger and
folds as before: 5 trials per fold, the best 3 averaged. b efficiency at 10 % light-quark fake rate, 1,351 b and 1,808
light-quark jets; errors from the event bootstrap.

| per-track outputs attached to IIII candidates | old | new, trial 1 of the per-track network | new, best of 3 | new trial 1 − old | new best − old |
|---|---|---|---|---|---|
| none (IIII candidates alone) | 0.352 ± 0.017 | – | – | – | – |
| fed OT track + vertex only | 0.403 ± 0.021 | 0.403 ± 0.019 | 0.412 ± 0.018 | +0.001 ± 0.013 | +0.009 ± 0.013 |
| fed OT track + vertex + refit outputs | 0.781 ± 0.012 | 0.835 ± 0.012 | 0.830 ± 0.011 | +0.054 ± 0.008 | +0.050 ± 0.008 |
| fed OT track + vertex + clusters, 1.1M, under-trained | 0.813 ± 0.013 | 0.793 ± 0.014 | 0.784 ± 0.014 | −0.021 ± 0.009 | −0.030 ± 0.009 |
| **fed OT track + vertex + clusters, 1.1M, equal steps** | 0.813 ± 0.013 | **0.804 ± 0.013** | – | **−0.010 ± 0.009** | – |
| fed OT track + vertex + clusters, 116k | 0.748 ± 0.016 | – | 0.773 ± 0.014 | – | +0.025 ± 0.012 |
| fed OT track + vertex + clusters, 56k | 0.777 ± 0.014 | – | 0.746 ± 0.015 | – | −0.031 ± 0.012 |
| fed OT track + vertex + clusters, 25k | 0.699 ± 0.018 | – | 0.706 ± 0.015 | – | +0.007 ± 0.013 |
| reference: seedlessRefit (AAAA candidates and jets) + network fed the refit's outputs | 0.801 ± 0.013 | – | – | – | – |

Against that seedlessRefit reference:
- **1.1M network at equal steps, trial 1: +0.003 ± 0.010;**
- network fed the refit's outputs (best of 3, under-trained): +0.030 ± 0.010;
- 1.1M network (best of 3, under-trained): −0.017 ± 0.011;
- 116k / 56k / 25k: −0.028 ± 0.013 / −0.054 ± 0.013 / −0.094 ± 0.014.

The reduced networks move by ±0.03 in both directions, which is the size of the tagger's own trial-to-trial variation.

### 4.4 What would make the comparison clean (choices for the physicist)

1. **Rerun every windowed network at equal optimizer steps (about 96 epochs instead of 30), 3 trials per fold, then
   the jets.**
   - Estimated time: 1.1M about 2.6 h (13 min per trial, peak ≤ 1.3 GB as measured inside the window); reduced
     networks about 1.5 h; the networks fed OT track + vertex (+ refit outputs) about 0.3 h; jets 10 min. In all,
     about 4.5 h, outside the lane, one job at a time.
   - This answers "OT-only vertex and window, at equal training".
2. **As 1, plus the 1.1M network trained on all tracks with the OT-only vertex, evaluated inside the window.**
   - This separates the vertex change from the smaller training set.
   - Estimated time: about 2.4 h more. Its first-round runs peaked at 1.33-1.46 GB, so it goes through the lane.
3. **DONE (20:56-21:28 CST):** the 1.1M network at equal steps, 1 trial per fold; results above.
   - Its remaining gap is not under-training: validation loss stopped improving.
   - Option 2 is what separates the smaller training set from the vertex change.
4. **Accept the present numbers** as a lower bound for the new networks.

Code and outputs:
- **Code:** `~/smartpixels/scratch_local/fisher_condensate/`: `run_fishertracks.sh`, `run_fishertracks2.sh`,
  `run_fishertracks3.sh`, `eval_window.py`, `eval_window_trials.py`, `eval_window_tags.py`, `select_best.py`.
- **Tables:** `out/fishertracks_retrain{,_trials}_tables.md`, `out/fishertracks_refit_diagnostic_tables.md` and
  `out/fishertracks_jets{,_trials}_tables.md`, with JSON beside each.
- **Predictions:** WDMac `fisher_condensate/preds/*W*` and `jetpreds/*__otv*`.
