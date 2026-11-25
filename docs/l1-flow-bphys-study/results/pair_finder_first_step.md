# Displaced track-pair finder, first step: results

2026-11-15. Stage C of the displacement-head follow-ups; design: `../DESIGN_displaced_pair_finder.md`. Code: branch `spixbits`,
`eval_refitq/spixbits/pair_finder.py` (its docstring is the specification), using the shared definitions of
`displacement.py`. Numbers: `pair_finder_report_<collection>.json` beside this file. Lane jobs 15:10 and 15:11 CST, normal
Docker check. No network for the pairs; cuts and one-variable scans only. SmartPixels angles are placeholders: no design
conclusion is drawn.

## What was done

- Events: the displacement heads' sample, 1,150 study-tier events at 200 pileup ("unquantized, no cluster limit"; TTbar files 1–3, 5,
  7–10 and seven H→ττ files; files 4 and 6 enter nothing).
- Per-track displacement heads (second version) **out of fold**: five folds by event identity, every track scored by a model
  trained on the other four folds, so all 1,150 events can be used without scoring a track with a model that saw its event.
- Pairs: outer-tracker tracks (five-parameter fit) of opposite charge within ΔR < 1; the two circles in the transverse plane;
  the vertex is the crossing ahead of both tracks' points of closest approach with the smaller |z₁ − z₂| (where the circles do
  not cross: the midpoint of their closest approach, the gap kept). Masses under ππ, pπ, ee with momenta at the vertex.
  Checked on truth: the track circle passes the particle's true production vertex within 0.04 cm (median); for true K0S pairs
  the vertex radius is right to 1.4 cm (68 %), m(ππ) to 27 MeV (68 %).
- Truth: a pair is a true K0S when its tracks' particles are the π⁺ and π⁻ of one K0S; "other true vertex" when the two
  particles share another production vertex beyond 0.5 cm (Λ, conversions, material); random otherwise.
- Preselection (geometry only): windows at the 98 % point of the true K0S pairs of the non-test events, then frozen. Nothing
  else was tuned, and nothing on the test events.
- Scans after the preselection, efficiency for true K0S (both pions tracked) against random pairs per event:
  without head quantities — min over the two tracks of |d0|/σ(d0); the vertex radius R. With head quantities — min over the
  two tracks of P(class ≥ 1) ("both displaced"); min over the two tracks of P(the class that holds R on that track's
  trajectory); the first one requiring in addition that the two tracks' low–high ranges overlap and both hold R (ranges
  widened by 20 %).

## Results

### Prompt collection (baseline)

Pairs per event: 8630 opposite-charge, 854 within ΔR < 1, 563 with a vertex kept (R < 60 cm, |dz| < 10 cm, gap < 5 cm). True K0S with both pions tracked: 217 in 1150 events (the denominator). Track charge from the curvature agrees with the particle's for 99.98 % of matched tracks.

Preselection windows (98 % points of the 218 true K0S pairs of the non-test events): |dz| < 5.93 cm, gap ≤ 0.054 cm, cos(pointing) > 0.9916, |m(ππ) − m(K0S)| < 268 MeV.

| stage | events | K0S found / both tracked | random pairs per event | other true-vertex pairs per event | found / all by true decay radius (< 2.85 / 2.85–5.95 / 5.95–10.3 / 10.3–14.5 / > 14.5 cm) |
|---|---|---|---|---|---|
| vertex kept | all | 214/217 = 0.986 | 560.9 | 1.64 | 46/47 / 39/39 / 44/44 / 32/33 / 53/54 |
| preselection | all | 204/217 = 0.940 | 35.9 | 1.01 | 43/47 / 38/39 / 43/44 / 30/33 / 50/54 |
| vertex kept | test | 42/44 = 0.955 | 552.6 | 1.75 | 14/15 / 9/9 / 9/9 / 5/6 / 5/5 |
| preselection | test | 40/44 = 0.909 | 35.4 | 1.06 | 13/15 / 9/9 / 9/9 / 4/6 / 5/5 |

Efficiency for true K0S after the preselection, scanning one variable, all 1,150 events:

| scanned variable | detector scenario | at 10 random pairs per event | at 1 | at 0.1 | at 1: found / all by true decay radius |
|---|---|---|---|---|---|
| min d0/sigma of the two tracks | any | 0.72 (156/217) | 0.39 (85/217) | 0.05 (10/217) | 6/47 / 14/39 / 18/44 / 20/33 / 27/54 |
| vertex radius R | any | 0.27 (58/217) | 0.00 (0/217) | 0.00 (0/217) | 0/47 / 0/39 / 0/44 / 0/33 / 0/54 |
| min P(class >= 1) of the two tracks | AAAA | 0.90 (195/217) | 0.63 (136/217) | 0.15 (33/217) | 2/47 / 27/39 / 39/44 / 24/33 / 44/54 |
| min P(class holding R) of the two tracks | AAAA | 0.03 (6/217) | 0.00 (0/217) | 0.00 (0/217) | 0/47 / 0/39 / 0/44 / 0/33 / 0/54 |
| min P(class >= 1), ranges overlap and hold R | AAAA | 0.54 (117/217) | 0.54 (117/217) | 0.24 (51/217) | 10/47 / 27/39 / 37/44 / 21/33 / 22/54 |
| min P(class >= 1) of the two tracks | AAAI | 0.89 (194/217) | 0.64 (139/217) | 0.14 (31/217) | 2/47 / 28/39 / 38/44 / 26/33 / 45/54 |
| min P(class holding R) of the two tracks | AAAI | 0.03 (6/217) | 0.00 (0/217) | 0.00 (0/217) | 0/47 / 0/39 / 0/44 / 0/33 / 0/54 |
| min P(class >= 1), ranges overlap and hold R | AAAI | 0.53 (116/217) | 0.53 (116/217) | 0.22 (47/217) | 9/47 / 26/39 / 36/44 / 25/33 / 20/54 |
| min P(class >= 1) of the two tracks | IAAA | 0.87 (188/217) | 0.57 (124/217) | 0.09 (19/217) | 4/47 / 8/39 / 32/44 / 30/33 / 50/54 |
| min P(class holding R) of the two tracks | IAAA | 0.05 (10/217) | 0.00 (0/217) | 0.00 (0/217) | 0/47 / 0/39 / 0/44 / 0/33 / 0/54 |
| min P(class >= 1), ranges overlap and hold R | IAAA | 0.47 (103/217) | 0.47 (103/217) | 0.13 (29/217) | 21/47 / 13/39 / 29/44 / 22/33 / 18/54 |

Efficiency for true K0S after the preselection, scanning one variable, test events of the heads' split only:

| scanned variable | detector scenario | at 10 random pairs per event | at 1 | at 0.1 | at 1: found / all by true decay radius |
|---|---|---|---|---|---|
| min d0/sigma of the two tracks | any | 0.66 (29/44) | 0.36 (16/44) | 0.02 (1/44) | 2/15 / 2/9 / 6/9 / 3/6 / 3/5 |
| vertex radius R | any | 0.20 (9/44) | 0.00 (0/44) | 0.00 (0/44) | 0/15 / 0/9 / 0/9 / 0/6 / 0/5 |
| min P(class >= 1) of the two tracks | AAAA | 0.84 (37/44) | 0.45 (20/44) | 0.14 (6/44) | 0/15 / 5/9 / 9/9 / 3/6 / 3/5 |
| min P(class holding R) of the two tracks | AAAA | 0.05 (2/44) | 0.00 (0/44) | 0.00 (0/44) | 0/15 / 0/9 / 0/9 / 0/6 / 0/5 |
| min P(class >= 1), ranges overlap and hold R | AAAA | 0.39 (17/44) | 0.39 (17/44) | 0.16 (7/44) | 2/15 / 4/9 / 8/9 / 2/6 / 1/5 |
| min P(class >= 1) of the two tracks | AAAI | 0.84 (37/44) | 0.52 (23/44) | 0.14 (6/44) | 0/15 / 7/9 / 9/9 / 3/6 / 4/5 |
| min P(class holding R) of the two tracks | AAAI | 0.05 (2/44) | 0.00 (0/44) | 0.00 (0/44) | 0/15 / 0/9 / 0/9 / 0/6 / 0/5 |
| min P(class >= 1), ranges overlap and hold R | AAAI | 0.43 (19/44) | 0.43 (19/44) | 0.20 (9/44) | 1/15 / 4/9 / 9/9 / 3/6 / 2/5 |
| min P(class >= 1) of the two tracks | IAAA | 0.80 (35/44) | 0.48 (21/44) | 0.05 (2/44) | 1/15 / 3/9 / 9/9 / 3/6 / 5/5 |
| min P(class holding R) of the two tracks | IAAA | 0.02 (1/44) | 0.00 (0/44) | 0.00 (0/44) | 0/15 / 0/9 / 0/9 / 0/6 / 0/5 |
| min P(class >= 1), ranges overlap and hold R | IAAA | 0.41 (18/44) | 0.41 (18/44) | 0.07 (3/44) | 6/15 / 2/9 / 7/9 / 2/6 / 1/5 |

The requirement "the two tracks' low–high ranges overlap and both hold R" alone, after the preselection (all events): AAAA: efficiency 0.54 at 0.71 random pairs per event; AAAI: efficiency 0.53 at 0.70 random pairs per event; IAAA: efficiency 0.47 at 0.86 random pairs per event.

### Extended collection (beyond baseline)

Pairs per event: 16888 opposite-charge, 1957 within ΔR < 1, 1101 with a vertex kept (R < 60 cm, |dz| < 10 cm, gap < 5 cm). True K0S with both pions tracked: 349 in 1150 events (the denominator). Track charge from the curvature agrees with the particle's for 99.96 % of matched tracks.

Preselection windows (98 % points of the 387 true K0S pairs of the non-test events): |dz| < 4.78 cm, gap ≤ 0.041 cm, cos(pointing) > 0.9982, |m(ππ) − m(K0S)| < 269 MeV.

| stage | events | K0S found / both tracked | random pairs per event | other true-vertex pairs per event | found / all by true decay radius (< 2.85 / 2.85–5.95 / 5.95–10.3 / 10.3–14.5 / > 14.5 cm) |
|---|---|---|---|---|---|
| vertex kept | all | 345/349 = 0.989 | 1098.0 | 2.67 | 47/48 / 47/47 / 65/65 / 49/50 / 137/139 |
| preselection | all | 327/349 = 0.937 | 63.3 | 1.52 | 44/48 / 43/47 / 63/65 / 47/50 / 130/139 |
| vertex kept | test | 59/62 = 0.952 | 1145.9 | 3.02 | 14/15 / 10/10 / 12/12 / 9/10 / 14/15 |
| preselection | test | 55/62 = 0.887 | 76.3 | 1.73 | 13/15 / 9/10 / 12/12 / 8/10 / 13/15 |

Efficiency for true K0S after the preselection, scanning one variable, all 1,150 events:

| scanned variable | detector scenario | at 10 random pairs per event | at 1 | at 0.1 | at 1: found / all by true decay radius |
|---|---|---|---|---|---|
| min d0/sigma of the two tracks | any | 0.08 (28/349) | 0.00 (1/349) | 0.00 (0/349) | 0/48 / 0/47 / 0/65 / 0/50 / 1/139 |
| vertex radius R | any | 0.01 (3/349) | 0.00 (1/349) | 0.00 (0/349) | 0/48 / 0/47 / 0/65 / 0/50 / 1/139 |
| min P(class >= 1) of the two tracks | AAAA | 0.53 (185/349) | 0.14 (50/349) | 0.06 (21/349) | 0/48 / 1/47 / 2/65 / 3/50 / 44/139 |
| min P(class holding R) of the two tracks | AAAA | 0.03 (9/349) | 0.00 (0/349) | 0.00 (0/349) | 0/48 / 0/47 / 0/65 / 0/50 / 0/139 |
| min P(class >= 1), ranges overlap and hold R | AAAA | 0.64 (225/349) | 0.30 (105/349) | 0.07 (25/349) | 1/48 / 13/47 / 32/65 / 14/50 / 45/139 |
| min P(class >= 1) of the two tracks | AAAI | 0.50 (173/349) | 0.13 (46/349) | 0.06 (20/349) | 0/48 / 0/47 / 2/65 / 3/50 / 41/139 |
| min P(class holding R) of the two tracks | AAAI | 0.03 (10/349) | 0.00 (1/349) | 0.00 (0/349) | 1/48 / 0/47 / 0/65 / 0/50 / 0/139 |
| min P(class >= 1), ranges overlap and hold R | AAAI | 0.64 (225/349) | 0.26 (89/349) | 0.08 (29/349) | 1/48 / 14/47 / 20/65 / 10/50 / 44/139 |
| min P(class >= 1) of the two tracks | IAAA | 0.43 (151/349) | 0.13 (44/349) | 0.06 (22/349) | 0/48 / 1/47 / 1/65 / 4/50 / 38/139 |
| min P(class holding R) of the two tracks | IAAA | 0.03 (10/349) | 0.00 (1/349) | 0.00 (0/349) | 1/48 / 0/47 / 0/65 / 0/50 / 0/139 |
| min P(class >= 1), ranges overlap and hold R | IAAA | 0.60 (208/349) | 0.23 (79/349) | 0.09 (31/349) | 0/48 / 1/47 / 22/65 / 13/50 / 43/139 |

Efficiency for true K0S after the preselection, scanning one variable, test events of the heads' split only:

| scanned variable | detector scenario | at 10 random pairs per event | at 1 | at 0.1 | at 1: found / all by true decay radius |
|---|---|---|---|---|---|
| min d0/sigma of the two tracks | any | 0.03 (2/62) | 0.00 (0/62) | 0.00 (0/62) | 0/15 / 0/10 / 0/12 / 0/10 / 0/15 |
| vertex radius R | any | 0.00 (0/62) | 0.00 (0/62) | 0.00 (0/62) | 0/15 / 0/10 / 0/12 / 0/10 / 0/15 |
| min P(class >= 1) of the two tracks | AAAA | 0.32 (20/62) | 0.15 (9/62) | 0.03 (2/62) | 0/15 / 0/10 / 2/12 / 2/10 / 5/15 |
| min P(class holding R) of the two tracks | AAAA | 0.06 (4/62) | 0.00 (0/62) | 0.00 (0/62) | 0/15 / 0/10 / 0/12 / 0/10 / 0/15 |
| min P(class >= 1), ranges overlap and hold R | AAAA | 0.50 (31/62) | 0.24 (15/62) | 0.06 (4/62) | 0/15 / 1/10 / 5/12 / 3/10 / 6/15 |
| min P(class >= 1) of the two tracks | AAAI | 0.31 (19/62) | 0.11 (7/62) | 0.03 (2/62) | 0/15 / 0/10 / 1/12 / 0/10 / 6/15 |
| min P(class holding R) of the two tracks | AAAI | 0.06 (4/62) | 0.00 (0/62) | 0.00 (0/62) | 0/15 / 0/10 / 0/12 / 0/10 / 0/15 |
| min P(class >= 1), ranges overlap and hold R | AAAI | 0.55 (34/62) | 0.19 (12/62) | 0.10 (6/62) | 0/15 / 1/10 / 2/12 / 3/10 / 6/15 |
| min P(class >= 1) of the two tracks | IAAA | 0.24 (15/62) | 0.10 (6/62) | 0.03 (2/62) | 0/15 / 0/10 / 1/12 / 1/10 / 4/15 |
| min P(class holding R) of the two tracks | IAAA | 0.03 (2/62) | 0.02 (1/62) | 0.00 (0/62) | 1/15 / 0/10 / 0/12 / 0/10 / 0/15 |
| min P(class >= 1), ranges overlap and hold R | IAAA | 0.52 (32/62) | 0.18 (11/62) | 0.03 (2/62) | 0/15 / 0/10 / 3/12 / 2/10 / 6/15 |

The requirement "the two tracks' low–high ranges overlap and both hold R" alone, after the preselection (all events): AAAA: efficiency 0.64 at 4.50 random pairs per event; AAAI: efficiency 0.64 at 3.66 random pairs per event; IAAA: efficiency 0.60 at 4.60 random pairs per event.

## Reading

- **Step 1 works as geometry**: 94 % of the true K0S with both pions tracked pass the preselection on both collections
  (98–99 % have a kept vertex), flat in decay radius. The price is the number of random pairs: 36 per event on the prompt
  collection, 63 on the extended one, after the preselection. The 98 % rule makes the mass window almost empty of meaning
  (±270 MeV, set by tails; the core resolution is 27 MeV): a tighter mass window is the obvious next cut and was **not**
  applied, because the windows were fixed by rule beforehand.
- **Prompt collection: the displacement heads help clearly.** At 1 random pair per event the efficiency is 0.63 (AAAA),
  0.64 (AAAI), 0.57 (IAAA) with "both tracks displaced" against 0.39 with the classical min |d0|/σ(d0); at 10 per event
  0.87–0.90 against 0.72. The gain sits where the heads can see: decays beyond the first crossed surface (AAAA at 1 per
  event: 27/39, 39/44, 24/33, 44/54 in the four outer radius bins against 14/39, 18/44, 20/33, 27/54). **Inside 2.85 cm the
  heads find nothing** (2/47 against 6/47): a K0S decaying inside the first surface is class 0 for both tracks.
- **Requiring the two ranges to agree with each other and with the vertex** is a strong cut by itself: 0.54 efficiency at
  0.7 random pairs per event (AAAA, AAAI), and it gives the best low-rate point (AAAA and AAAI: 0.22–0.24 at 0.1 per event against 0.14–0.15
  without it; IAAA 0.13 against 0.09; d0 significance 0.05). It costs efficiency beyond 14.5 cm (22/54 against 44/54), where the open last class
  makes the range wide and the vertex radius from two outer-tracker circles is poorly known.
- **"P(the class that holds R)" alone is useless as a scan variable** (efficiency 0 at 1 per event): a random pair of prompt
  tracks with a small R has probability 1 for class 0 on both tracks and outranks everything. As designed it should have been
  restricted to vertices beyond the first surface; reported as registered, not repaired.
- **The vertex radius alone** separates nothing (random pairs of nearly parallel tracks cross anywhere).
- **Extended collection: much harder, and the head outputs are not enough as they are.** d0 significance fails (0.08 at 10
  random pairs per event): the collection is full of tracks with large |d0|. "Both displaced" reaches 0.43–0.53 at 10 per
  event and 0.13–0.14 at 1; with the range requirement 0.60–0.65 at 10 and 0.23–0.30 at 1, almost all beyond 14.5 cm
  without it. The likely reason, not verified here: 23 % of extended tracks have no particle (fakes); the displacement head
  was not trained on them and gives them outputs like any track, so pairs with a fake track pass as displaced. The design
  review raises the same point (its decision 3).
- **Test events alone** (44 true K0S on prompt, 62 on extended): same ordering, but with these counts the differences are 1–2
  binomial errors (prompt AAAA at 1 per event: 20/44 with the heads against 16/44).

## Choices, limits, and what was not done

1. **Out-of-fold heads** instead of the stage-A models: the stage-A models were trained on 80 % of these events. The numbers
   "all events" use every event; the preselection windows were set on the non-test 80 % of them (a 98 % containment rule, so
   the bias on the efficiency is at the per-cent level).
2. One code decision was taken after looking at true pairs of all events during development: preferring the crossing ahead
   of both tracks (the design says the pair should point back to the beam line; without it 2 % of true pairs pointed
   backwards). No cut value was chosen that way.
3. Two faults were caught by the code's own checks before any result was read, fixed, and the pairs and analysis rerun: the
   track charge sign was first taken from a sum that included unmatched tracks' fill values (wrong on the extended collection:
   0.04 % agreement; now 99.96 %, and the code refuses below 99 %); and the tracks of AAAI and IAAA were not aligned with
   AAAA's (the scenario files hold the same events in another order; now aligned by event identity and track number and
   checked to be the same tracks).
4. A true K0S counts once however many duplicate tracks its pions have; random pairs are counted as pairs.
5. **Count to reconcile**: 217 (prompt) and 349 (extended) true K0S with both pions tracked in these 1,150 events;
   `COUNTS.md` quotes about 100 and 176 per 1,000 TTbar events. The definitions differ at least in the event sample (here
   with 350 H→ττ events) and possibly in the tracking requirement; I have not reconciled them.
6. Λ and conversions: masses are computed, not used. No per-track SmartPixels window quantities (the design's step 2) beyond
   what the displacement heads already read. No quantization scenario. Efficiencies carry binomial errors of about 0.03 (all
   events) and 0.07 (test events); no error on the random-pair rates.
7. Files 4 and 6: their tracks enter no pair, no fit and no number; the loader builds their caches as elsewhere.
