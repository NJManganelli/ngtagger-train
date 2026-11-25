# Review of the per-track displacement head design

2026-11-15, 12:20 CST (the machine's clock). Fresh-context review asked by the physicist. Read-only: no code edited,
no training launched, nothing deleted or committed. This file is the only thing written in the archive.

Reviewed: `displacement_heads.md` (first version), `displacement_heads_v2.md` (second version) and the json beside
them; code on branch `spixbits` (`eval_refitq/spixbits/displacement.py`, `displacement_heads.py`, `retrain_heads.py`,
`retrain_heads_q.py`, `tagger_sp/quant_shift.py`, `tagger_sp/common.py`, `tagger_sp/slimtier.py`,
`src/ngtagger/train/trackmva.py`); `l1-flow-bphys-study/INVENTORY.md` and `DESIGN_displaced_pair_finder.md`.

Words: *detector scenario* = AAAA, AAAI, IAAA, IIII; *collection* = prompt (baseline) or extended (beyond baseline);
*study tier* = the 1,000 TTbar + 350 H→ττ events with tracking particles and the cluster table; *slim tagger tier* =
the 8,500 common TTbar events. Radii are transverse, in cm, from the beam line. "Own cluster" = a SmartPixels
cluster whose dominant charge contributor is the track's matched tracking particle (cluster table, truth).
"Foreign hit" = a hit the refit accepted that is not the particle's own.

**SmartPixels angles are placeholders. Nothing below is a statement about angle quality or detector design; where
angles appear I say only what a design would be able to use.**

## 0. What I checked myself, and what I took from the write-ups

Checked myself (light read-only Python on the stored files; my scripts are in
`/private/tmp/claude-501/-Users-nmangane-smartpixels/5a9463b5-7c66-4c4e-9f35-3727d849d3b9/scratchpad/`, files
`chk1.py` … `chk7.py`; that folder is temporary):

- Column lists and fill of the refit-hit table, cluster table and track tables, on study-tier file
  `spstudy_AAAA_f01_100ev.root` and on slim-tier file `taggertier_1.root` (AAAA).
- Geometric class against the particle's own clusters, the rate of missing first-surface hits, and foreign hits, on
  study-tier TTbar files 1, 2, 3, 5 (400 events; training files only, files 4 and 6 not opened by me): AAAA prompt,
  AAAA extended, IAAA prompt.
- The stored first-version and second-version AAAA prompt models applied to the cached test tracks (38,586 tracks),
  for the questions of sections 2 and 4.
- Event identities of the study tier against the slim tagger tier.
- The code paths for labels, per-surface inputs, truth screening and the split, by reading.

Taken from the write-ups without re-deriving: every jet-tagger number; the head-level tables of the two reports;
the trial counts; the statement that head inputs are bit-identical between cache versions; everything about the
extended collection's trained models, AAAI, and the quantization scenarios.

Not checked: the tagger code path end to end; the pair finder; the CMSSW refit source (I infer its behaviour from
the table contents and column titles).

## 1. Summary

1. **The target (count of crossed active surfaces inside the true production radius) is the right primary target.**
   The alternative "first surface with an own cluster" agrees with it for 96 % of matched tracks and 89–93 % of the
   displaced ones, but it mixes detector inefficiency into the displacement classes: with it, about 70 % of
   the class "first own hit on the second crossed surface" would be particles from inside the first surface that
   simply missed it. Keep the geometric target; use own-cluster truth to clean the label near the surfaces and as an
   auxiliary output. Two changes are worth making: no cap on the forward classes, and a cumulative ("beyond the k-th
   surface") formulation.
2. **The inputs carry only part of the tells the physicist names.** Present: per surface, hit accepted or not, and
   for an accepted hit the running pulls in x, y and of both angles. The refit runs from the outside in, so the
   running pull of a hit *is* its compatibility with the fit made from the outer tracker plus the outer accepted
   hits. Missing: anything about a cluster that was not accepted (the table stores nothing for such a crossing), the
   comparison with the outer-tracker-only projection (columns exist; empty in the study-tier files, filled in the
   slim tier), the fitted d0 / z0 before the inner hits were added, the χ² increments and choice margins that are
   stored but not read. The pulls are given signed to a depth-3 tree model.
3. **The null result for the per-surface inputs on "displaced against prompt" is believable, and the reason is the
   figure of merit, not a bug.** At the 1 % working point the surviving "inside 1 cm" tracks are badly measured
   prompt tracks that have both a large fitted |d0| (median 0.28 cm) and no hit on the first crossed surface (81 % of
   them): the two tells fail together. At 10 % a plain cut on |d0| already keeps 96.5 %. Neither point can show what
   per-surface inputs do. I found no error in the slot mapping or the labels that would hide a gain.
4. **I found no truth leakage and no train/test mixing at head level.** One written statement is inexact (files 4
   and 6 are opened to build caches, then masked out of every fit and figure). The statement "no event is shared"
   between the head sample and the tagger sample is correct, but only by luck of checking: the two tiers carry the
   *same* (run, lumi, event) numbers for *different* physics events.
5. **The quoted figures do not measure the stated goal.** What should be quoted is in section 4.
6. **The disappearance of the tagger gain is about a 2-error effect per detector scenario**, and the head-level
   evidence for the proposed explanation is weaker than the second report suggests: the first version's regressed
   ln r does see displacement inside the first surface where the second version's outputs are blind, but it is
   barely better there than |d0|/σ(d0), which the tagger already reads. The one-hour test named in the second report
   should be run before anything is designed for the tagger.
7. **Recommended design** (section 7): one binary "is the production point beyond this surface" tree model applied
   at every crossed active surface, inputs re-expressed relative to that surface; trained first on the study tier
   with stored columns only (no new scan, no new refit), then on the slim tagger tier, which has the label and seven
   times the tracks.

## 2. The target

### 2.1 Is the count of crossed active surfaces inside the production radius the right encoding?

Yes as the primary target, with the corrections of 2.3. Reasons:

- It is what the downstream users need. The pair finder and the radius range need "where the particle was made",
  not "where the detector happened to record it first". The two differ by inefficiency.
- It is defined for every matched track from columns present in both tiers (`tp_vx`, `tp_vy`, `tp_tanL`, `tp_z0` on
  the outer-tracker track table; I confirmed the columns are in the slim tier).
- It translates to a radius interval by geometry alone, as the physicist asked.

The physicist's phrase "displacement of the track's true first hits" can also be read literally as *the first
surface on which the particle left a cluster*. I compared the two on 400 study-tier events (AAAA, prompt collection,
73,018 matched tracks). Entries: number of tracks; "index" counts the crossed active surfaces from the inside,
starting at 0.

| geometric count (surfaces inside the production radius, not capped) | tracks | first crossed surface with an own cluster: index 0 | 1 | 2 | 3 | 4 | 5 | none |
|---|---|---|---|---|---|---|---|---|
| 0 | 68,745 | 66,546 | 2,121 | 74 | 2 | 0 | 0 | 2 |
| 1 | 982 | 128 | 764 | 86 | 4 | 0 | 0 | 0 |
| 2 | 835 | 0 | 78 | 704 | 49 | 0 | 0 | 4 |
| 3 | 605 | 0 | 0 | 42 | 414 | 2 | 0 | 147 |
| 4 | 851 | 0 | 0 | 0 | 26 | 182 | 2 | 641 |
| 5 | 922 | 0 | 0 | 0 | 0 | 10 | 10 | 902 |
| 6 | 78 | 0 | 0 | 0 | 0 | 0 | 0 | 78 |

- The two agree for 96.3 % of matched tracks; for 88.8 % of those with geometric count ≥ 1; for 92.4 % of K0S pions
  with count ≥ 1 (extended collection: 96.2 / 89.9 / 93.5 %; IAAA prompt: 96.3 / 93.0 / 95.5 %).
- **Why the own-cluster index must not be the primary target:** 2,121 particles produced inside the first surface
  have their first own cluster on the second crossed surface, against 764 that were really produced between the
  first and second. A class defined by the first own cluster on the second crossed surface would hold 2,963 tracks, 72 % of them inefficiency. The geometric target keeps
  those 2,121 where they belong (class 0) and asks the model to learn that a missing first hit is not proof of
  displacement. That is the harder and the correct problem.
- **Where the own-cluster truth is better:** at the surfaces themselves. A barrel layer is not a cylinder; layer 1
  spans r = 2.75–3.75 cm (`INVENTORY.md`). Of tracks whose first crossed surface is barrel layer 1 (one file,
  18,243 matched tracks), the share with an own cluster on layer 1 is 97 % for production radius below 0.1 cm,
  93 % at 1–2.5 cm, **44 % at 2.5–2.85 cm, 38 % at 2.85–3.3 cm, 23 % at 3.3–3.75 cm**, 0 % beyond. So the nominal
  boundary at 2.85 cm labels by coin flip over a band about 1.2 cm wide. This is not a small population: material
  interactions and conversions are made *in* the layers. In 400 events, of 5,496 matched tracks produced beyond
  1 cm, 868 with |η| < 1.5 are produced within the radial span of one of the four barrel layers (350 at layer 1),
  and electrons are 28 % of them. This is the 13 % of geometric count 1 with an own cluster on the first surface in
  the table above.

### 2.2 The alternatives asked about

- **Regression of the first-hit radius or of path length.** Not recommended. A single track carries no continuous
  information about where inside a gap between two surfaces it was made; the information is discrete (which
  surfaces have a compatible hit) plus d0, and d0 depends on the decay angle as much as on the radius. The first
  version's regression showed this (68 % width of ln r 0.81–0.96 against a true spread of 0.51 beyond layer 2), and
  my check agrees: for test tracks produced at 0.1–2.85 cm the rank correlation of the regressed ln r with the true
  ln r is 0.47, and that of plain |d0| is 0.51. The continuous radius belongs to the pair vertex, not to the track.
- **Ordinal / cumulative formulation.** Recommended, replacing the softmax. The downstream quantities are already
  cumulative (P(class ≥ k), the range), the classes are ordered, and a softmax over 4–5 classes with 93 % of the
  tracks in class 0 spends its trees on the prior. See 7.1 for the form I recommend (one binary model per boundary,
  shared across boundaries).
- **Hybrid (classes plus a continuous quantity inside the first surface).** Only for the jet tagger, and only if the
  test of section 5 says the gain is real. For the displaced-decay goal it adds nothing.
- **Own-cluster index as an auxiliary output**, not a replacement: "the innermost accepted hit is the particle's
  own" or, per surface, "the accepted hit is the particle's own". This is the output that tells a downstream user
  not to trust the refitted d0, and it is the quantity the pulls and angles most directly inform. The truth for it
  (`selHitClass` in the refit-hit table) is in both tiers.

### 2.3 The special populations

- **Particles with no own SmartPixels cluster at all.** 1,757 of 73,018 matched prompt-collection tracks (2.4 %) and
  3,649 of 79,950 on the extended collection (4.6 %) in AAAA; all but 2 are produced beyond 1 cm, almost all beyond
  their last crossed surface. The geometric target handles them without a special case: they are the last class.
  What matters is that for them **every accepted hit is foreign**, and there are many: of tracks produced beyond
  four crossed surfaces, 96–100 % carry at least one accepted foreign hit (beyond one surface: 26 %; beyond two:
  37 %; beyond three: 65 %). "No hits at all" is therefore not what the far-displaced class looks like at
  200 pileup; "hits with poorer compatibility" is.
- **Inefficiency and gaps.** For particles produced inside 1 cm, the first crossed surface has no own cluster for
  3.0 % (2.1 % at 1 < |η| < 2, 4.7 % at |η| > 2) and no accepted hit for 7.4 % (6.3 % central, 11.3 % at |η| > 2).
  Two thirds of the tracks without an accepted first-surface hit do have an own cluster there that the refit did
  not take (the window is empty in 98 % of these cases, so the cluster lay outside the window). Both effects put a
  floor of several per cent under any "missing first hit" signature. The second report is right that the table
  cannot tell a gap from a missed hit: I confirm that a crossing without an accepted hit has module identifier 0
  and no other content (both tiers).
- **Fakes (tracks without a particle).** 1.4 % of the prompt collection, 23 % of the extended one. They have no
  label, are left out of training and of every figure, and at application get outputs like any track. For the
  prompt collection that is acceptable. For the extended collection, where the pair finder mostly lives, it is not:
  the background rates in the reports are stated per matched track and leave out a quarter of the tracks. Options
  are in section 9.
- **The capped forward classes.** The cap merges 25 % (AAAA) and 37 % (AAAI) of the displaced prompt-collection
  tracks into the last class. I see no reason for the cap other than the class counts "5 / 4 / 4" being read as a
  requirement; the physicist's words ask for classes "for valid layers in a scenario". With the per-boundary form
  of 7.1 the question disappears: every crossed surface is a boundary, whatever their number.
- **Tracks crossing fewer than N surfaces** (6 % AAAA, 24 % IAAA). The softmax can put probability on classes that
  do not exist for that track; `radius_range` then places that probability at 60 cm (an empty class has both edges
  at 60 cm). Not quantified by me; the per-boundary form removes it.

### 2.4 Is the truth available?

| truth | study tier | slim tagger tier |
|---|---|---|
| production vertex and true trajectory of the matched particle (the geometric label) | yes | **yes** (`L1TTrack_tp_vx`, `tp_vy`, `tp_tanL`, `tp_z0`; same on the extended table) |
| the accepted hit is the particle's own (`selHitClass`) | yes | yes (also `selTpIdx`) |
| the particle's own clusters on every surface, accepted or not | yes (cluster table) | no (cluster table dropped) |
| K0S pion flag | yes (pairing of tracking particles) | only when both pions are tracks (identical `tp_vx/vy/vz`) |
| heavy-flavour daughter flag | generator particles only | generator particles only |

## 3. The inputs

### 3.1 What the refit-hit table holds (checked on the files)

One entry per (track, surface) attempted; never two entries for the same track and surface (102,575 entries
checked). 69 % of entries have an accepted hit. **"Selected" and "accepted" are the same set**: there is no entry
with a cluster that was looked at and rejected.

- For an entry with an accepted hit: measured local x, y and their uncertainties; the running projection (local x,
  y, expected cot α, cot β) and its uncertainty; residuals; pulls in x, y, α, β; χ² increments in x, y, α, β; the
  measured cot α, cot β and their per-hit uncertainties; cluster size and charge; candidates in the window; the
  ranking χ² of the chosen candidate, the runner-up margin, the price of skipping, the two-layer choice; module
  identifier.
- For an entry without an accepted hit: the surface code and the candidate count (0 in 98 % of them), and for 2 %
  the price of skipping. Nothing else. No module identifier.
- Outer-tracker-only projection (`projOTLocalX/Y`, `projOTSigX/Y`, `projOTCotAlpha/Beta`): **empty in the
  study-tier files** (0 % filled, both collections), **filled in the slim tier** for 87 % of accepted hits. The two
  tiers were not written by the same code version, although both report refit version 3.
- **The refit runs from the outside in.** Median running projection uncertainty in local x of accepted hits:
  barrel layer 4: 172 µm, layer 3: 56 µm, layer 2: 36 µm, layer 1: 31 µm; disc 4: 359 µm … disc 1: 33 µm. So the
  running pull at a surface is the hit's distance from the fit built from the outer tracker and every accepted hit
  further out, in units of its uncertainty.

### 3.2 The physicist's tells, one by one

| tell | in the 104 inputs? | where it could come from |
|---|---|---|
| a hit is missing on an inner crossed surface | yes: per-surface "accepted", first surface without a hit, surfaces crossed before the first hit | — |
| compatibility of the best cluster in x, y, per surface | **only when the hit was accepted**; signed, not absolute; the residual in cm is given as well | absolute pulls and the χ² increments are stored columns, both tiers |
| compatibility of the best cluster on a surface where nothing was accepted | **no**, and not in the table | cluster table (study tier only) through the Python replay of the refit, or a re-run of the CMSSW refit writing the nearest cluster whatever its fate |
| α and β agreement with the predicted incidence angles, per surface | yes for accepted hits (signed pulls); the angle part of the selection (ranking χ², runner-up margin, skip price) is not read | stored columns, both tiers |
| fit with all accepted hits against fit with only the outermost compatible hits | **partly.** Per hit: the running pull is exactly "this hit against the fit from everything outside it". In aggregate: `spixShiftChi2`, `spixChi2ITAtOT`, `spixChi2ITAtRefit` are in the 38. Missing: the fitted d0 and z0 (and their uncertainties) *before* each inner hit was added, and each outer hit's residual against the *final* fit | not stored in either tier. The replay can write the running d0, z0 after each update; in CMSSW it needs new columns and a re-run |
| compatibility with the outer-tracker-only projection | no | stored and filled in the slim tier (accepted hits); empty in the study tier |
| is the crossing on active sensor | no | not in either tier for a crossing without a hit; needs the geometry (replay or CMSSW) |

On "leave-inner-hit-out refits": for the *innermost* accepted hit they would add nothing to what an outside-in
Kalman fit already recorded, because the state before the last update is the leave-innermost-out fit and the pull
of the last hit is its verdict. What a re-run (or the replay) would add is the **state** itself: d0, z0 and their
uncertainties as estimated from the outer tracker plus surfaces k and beyond, for each k. For a displaced track that
picked up foreign inner hits this is the quantity that says "the fit was sound until surface k and was pulled
inward after". It is the one new record I would ask for (section 7.4).

### 3.3 The null result of the second version: believable, or a sign of a problem?

Believable. What I measured on the AAAA prompt test tracks with the stored models:

- **The 1 % working point.** The 358 "inside 1 cm" test tracks with the highest P(class ≥ 1) are: 99 % in the
  displaced window (fitted |d0| > 0.02 cm; median |d0| 0.28 cm), 81 % without an accepted hit on the first crossed
  surface (all inside-1-cm tracks: 7.5 %), and 96 % produced inside 0.1 cm. They are prompt particles whose track
  lost its inner hit *and therefore* has a poorly measured d0. Missing inner hit and large |d0| are not two
  independent tells in the background; they are one failure. No per-surface input of the present kind can separate
  that track from a pion made at 4 cm.
- **The displaced tracks lost at that point** (53 %): 46 % have an accepted hit on their first crossed surface (a
  foreign hit, or a label in the ambiguous band of 2.1), and their median fitted |d0| is 0.13 cm.
- **Looser points are saturated by |d0|.** Efficiency for class ≥ 1 at 5 % / 10 % / 20 % of inside-1-cm tracks:
  second version 0.902 / 0.983 / 0.993; without per-surface inputs 0.896 / 0.983 / 0.995; first version 0.895 /
  0.985 / 0.995; a cut on |d0| 0.847 / 0.965 / 0.979.
- **Position pulls do separate own from foreign hits, moderately.** Among accepted hits on matched tracks (280,427;
  3.0 % foreign), √(pull_x² + pull_y²) separates foreign from own with an area under the curve of 0.77; rejecting
  10 % of own hits rejects 51 % of foreign ones (extended: 0.79 and 53 %; IAAA prompt: 0.75 and 47 %). Position
  only; I deliberately give no number for the angle pulls.

So the picture is consistent: "is it displaced" is decided by |d0| except in a tail where the per-surface inputs
fail together with |d0|; "where does it start" is where the per-surface inputs act, and the second report shows
they do (log loss −0.05 to −0.17).

Things that are real weaknesses but do not, in my judgement, explain the null:

- **Signed pulls and signed residuals.** A depth-3 tree needs two of its three levels to cut on |pull|. The other
  list in the code ("magnitudes") is the better one and is used only for the quantization scenarios. Both the
  residual in cm and the pull are given for x and y; the residual without its uncertainty is noise to the model.
- **Nothing about clusters that were not accepted**, and nothing that says how meaningful an empty window is (the
  running projection uncertainty is not an input; an empty 30 µm window and an empty 400 µm window are different
  evidence).
- **Model size unchanged** from 40 to 104 inputs (the report says so), and a softmax whose 100 rounds are shared by
  5 classes.
- **Two models split at fitted |d0| = 0.02 cm while |d0| is itself an input.** The prompt-window model sees 217 / 83
  / 66 / 187 displaced training tracks per class (AAAA) among 132,322. The split is inherited from the
  track-quality heads, where d0 is withheld; here it only starves one model.
- **Label noise** of about 11 % among displaced tracks (section 2.1).

### 3.4 Code check: per-surface inputs, labels, leakage, separation

No mistake found that changes a result. In detail:

- `crossings`, `true_class`, `slot_inputs`: surface codes, ordering by crossing radius, the mapping of a refit-hit
  entry to its slot, the NaN conventions and the four summary inputs are consistent with each other. The mapping
  writes one entry per (track, surface); I confirmed the table never has two. 99.4 % of accepted hits land in a
  slot (report); the rest sit on surfaces the nominal acceptance calls not crossed and are invisible to the
  per-surface inputs though counted in the aggregates. On one file 4.6 % of matched tracks have an own cluster on
  such a surface (the nominal disc radii 3.1–16.1 cm and barrel half-length 20.2 cm are approximations).
- The label uses the particle's true tanL, z0 and production radius; the inputs use the refit's tanL and z0, the
  refit-hit columns listed in `HIT_COLUMNS`, the 38 head inputs and the fitted |d0| and σ(d0). None is a truth
  column; `refuse_truth_columns` screens the refit-hit columns by title, and I read the titles: `selHitClass`,
  `clusterMerged`, `tpChargeFrac`, `tpLocalCot*` (and `selTpIdx` in the slim tier) are marked truth and are not
  read. **No truth leakage found.**
- One caution that is not leakage: for part of the clusters the placeholder angle is built from the true incidence
  angle of the cluster's dominant particle. The angle pulls of the present files therefore describe the placeholder,
  which is the standing rule already.
- Split: by event identity (training, validation, test); TTbar files 4 and 6 are flagged and excluded from the fit,
  from the validation choice, from the within-class shape table and from every figure. **Correct.** The sentence
  "files 4 and 6 are read by nothing here" is inexact: `load` builds the truth cache and the per-surface cache for
  every file of the manifest, and the cache folders do hold `ttbar_<scenario>_f04.npz` and `f06.npz`. The files are
  opened and their columns stored; they enter no fit and no number.
- Head sample against tagger sample: the first report says no event is shared. **True, but fragile.** All 1,000
  study-tier TTbar events have the same (run, lumi, event) as events of the slim tagger tier, and all are inside the
  tagger's 8,500 common events (198 of them in its test set). I compared five of them: the generated vertex z and
  the number of tracks differ, so they are different physics events that share identity numbers. Anything that
  ever joins the two tiers by identity will silently pair unrelated events.
- The heads are trained on study-tier files and applied to slim-tier files written by a different code version
  (3.1). Tracks per event (185 in both) and accepted-hit fractions per barrel layer (0.88 / 0.69 / 0.52 / 0.42
  against 0.88 / 0.70 / 0.52 / 0.43) agree, so I see no sign of a shift, on one file of each.

## 4. Figures of merit

What the reports quote, and why it does not measure the goal:

- "Displaced against produced inside 1 cm at 1 % and 0.1 %" is a |d0| measurement with a hit-pattern correction
  (3.3). It also leaves out of both sides the tracks produced at 1 cm to the first surface, which are exactly the
  neighbours the goal has to be told from.
- "Most probable class is the true one, given displaced" (80–88 %) renormalises away class 0. The plain confusion
  on the same test tracks (AAAA, prompt; `report_v2_prompt.json`) reads: of 499 tracks produced between the first
  and second crossed surface, 201 (40 %) are assigned there and 269 (54 %) to class 0; of 405 in the next class 164
  (40 %) right and 192 (47 %) to class 0; of 290 in the next, 42 (14 %) right and 206 (71 %) to class 0; of 1,075
  beyond the fourth, 565 (53 %) right and 495 (46 %) to class 0. Both statements are true; the second is the one a
  user of the head will experience.
- The calibration of the range "over all tracks" (16.0 / 50.1–50.6 / 85.0 %) is close to automatic: 93 % of the
  tracks are class 0 with probability near 1, and inside a class the range is drawn from the training tracks' own
  distribution. The informative lines are the ones for tracks the head calls displaced (true radius below the
  quoted median for 41–44 %, inside low–high for 63–70 %), and they show a bias.

What I would quote for the stated goal:

1. **Past the first active surface, against the right neighbours.** Signal: produced beyond the first crossed active
   surface. Against, separately: (a) produced at 0.1 cm to the first surface (heavy-flavour daughters, early K0S);
   (b) produced inside 0.1 cm *with fitted |d0| > 0.02 cm* (badly measured prompt); (c) on the extended collection,
   tracks without a particle. Working points at 10 % and 1 % of each, and the full curve for K0S pions.
2. **Per boundary:** for each crossed surface k, "beyond k" against "between k−1 and k" (neighbouring classes
   only). This is the number the pair finder needs and the one the per-surface inputs can move.
3. **The plain confusion among classes**, not renormalised, for all particles and for K0S pions.
4. **Per region of |η|:** barrel only (all crossed surfaces are barrel layers), transition, forward (discs). The
   missing-hit floor differs (6.3 % central, 11.3 % at |η| > 2), and the forward classes are the capped ones.
5. **Range:** coverage and width conditional on the *quoted* range (tracks whose quoted median lies in each gap),
   and for K0S pions the share whose true radius lies in the single most probable gap. Drop the all-track line or
   mark it as automatic.
6. **Own-or-foreign for the innermost accepted hit**, if the auxiliary output of 2.2 is adopted.
7. **Downstream:** K0S pair efficiency against random pairs per event with and without the head (the pair finder's
   own curve), which is the figure the head exists for.

Are the quoted errors adequate? Not for the conclusions drawn from them:

- Head-level differences use a bootstrap over tracks with tracks of one event treated as independent; the reports
  say "lower bound". K0S pions come in pairs and displaced tracks cluster in events (215 test events). An event
  bootstrap exists in the code base (`retrain_heads_q.boot_diff`) and should be used.
- The 0.1 % point is set by about 36 background tracks. Its values move by 0.02–0.05 between versions in both
  directions in the tables; none of that is readable.
- Each head is one model (the best of 20 by validation loss). The spread over trials is given for the validation
  loss only, not for any quoted efficiency.
- K0S pions per class in the test sample: 67–204 (prompt). A share near 0.4 then has a binomial error of 0.04–0.06
  before any event correlation. The neighbouring-class figures of merit above need the slim tier's statistics to be
  read at all.
- Tagger numbers: 3–5 kept trials of 10–20 with about 70 % failing the screen, the best three averaged. The quoted
  error (paired bootstrap ⊕ trial spread) does not include the selection.

## 5. Why the jet-tagger gain disappeared, and what to keep for the tagger

How strong is the disappearance? Both versions are compared with the same baseline training, so first minus second
in b efficiency at 10 % light-jet fake rate is 0.038 (AAAA), 0.027 (AAAI), 0.014 (IAAA), with errors I estimate at
0.017, 0.013, 0.026 if the two quoted errors are added in quadrature (they share the baseline, so this is an upper
estimate; the trial selection is not in them, so it is also a lower one). About 2 errors per detector scenario, the
three not independent. It is a real hint, not an established loss.

What I measured at head level (AAAA prompt test tracks; background = produced inside 0.01 cm, 33,791 tracks;
entries: area under the curve, efficiency at 10 % of background):

| signal | \|d0\|/σ(d0) | first version, regressed ln r | first version, P(r ≥ 2.85 cm) | second version, P(class ≥ 1) | second version, median of the range |
|---|---|---|---|---|---|
| produced at 0.1–1 cm (1,155) | 0.857, 0.73 | 0.878, 0.74 | 0.819, 0.48 | 0.821, 0.49 | 0.819, 0.44 |
| produced at 1–2.85 cm (580) | 0.945, 0.91 | 0.943, 0.93 | 0.911, 0.83 | 0.910, 0.83 | 0.912, 0.82 |
| produced beyond 2.85 cm (2,269) | 0.947, 0.93 | 0.979, 0.99 | 0.979, 0.99 | 0.979, 0.99 | 0.978, 0.98 |

- The second report's explanation holds in its first half: the second version's outputs are blind inside the first
  surface (96 % of test tracks produced inside 2.85 cm have the quoted median at the 0.01 cm floor; its class
  probabilities are no better than the first version's there), and the regressed ln r is not.
- Its second half is weaker than stated: where the regressed ln r sees, **|d0|/σ(d0) sees almost as well**, and the
  tagger already reads d0 and σ(d0) per constituent. The first report said so itself ("the same information, better
  prepared"). A gain of +0.03 to +0.05 in b efficiency from that repackaging is possible, but nothing at head level
  makes it likely, and the first version's result rests on 4 kept trials of 20.
- So both explanations stay open. **The test that separates them is the one the second report names and did not
  run:** tagger trainings with (i) the first version's four probabilities without ln r, (ii) ln r alone. The first
  version's probabilities are already computed for every track by `quant_shift.py` (`disp_v1p1` … `disp_v1p4`), so
  (i) needs no new head work. I recommend running it before designing anything for the tagger.

What the design should keep for the tagger, without bending the displaced-decay target:

- Give the tagger the cumulative probabilities P(beyond surface k) from the displacement head as they are. Their
  job in the tagger is to mark K0S, Λ and material-interaction tracks so that a large d0 is not read as heavy
  flavour.
- If the test shows the ln r gain is real, add **one separate small output** for the region inside the first
  surface (for example P(produced beyond 0.1 cm) and P(produced beyond 1 cm), trained on tracks of class 0 and 1),
  rather than moving the displacement head's boundaries. Heavy-flavour daughters and "past the first surface" are
  different questions with different backgrounds; one softmax serving both dilutes each.
- If the test shows no gain, give the tagger nothing extra and say the first version's number was a fluctuation.

## 6. Model form and firmware, briefly

- **Boosted trees on a fixed list** are the right choice for now. The inputs are a mix of flags, counts and pulls
  with many absent values, which trees take as they come; the training sample holds about 8,800 displaced tracks (AAAA, prompt);
  and the existing heads already go through conifer. The present size (depth 3, 100 rounds, 4–5 classes, two
  windows: up to 1,000 trees per detector scenario) is at the upper end of what one would put per track at L1; the
  per-boundary form of 7.1 is one binary model of about 100 trees evaluated up to six times, which can be
  time-multiplexed.
- **A small network over per-surface slots** with shared weights per slot uses the structure better in principle
  and is the natural form if the nearest-cluster record of 7.4 is added (a short ordered sequence of surfaces). I
  would not move to it before the slim tier is used for training: with a few thousand displaced tracks it would be
  tuned on noise, and the tagger study's 70 % failure of trials is a warning about small networks here.
- The per-surface inputs themselves are cheap at L1 only if the refit emits them: they are Kalman by-products
  (pull, χ² increment, window count) and add words to the track record, not logic. The running d0 after each
  update is the same kind of by-product. The nearest non-accepted cluster is new logic in the refit's window.
- All of this is plausibility, not a resource estimate. I have not synthesised anything.

## 7. Recommended design

### 7.1 Target and outputs

- **One binary question per crossed active surface k of the track: "was the particle produced beyond this
  surface?"**, answered by a single model applied at every k, with the inputs expressed relative to k (7.2). No cap:
  a forward track is asked up to six times. IAAA needs no special case (its first boundary is its first crossed
  active surface, as the physicist described). IIII has no boundary and no head, as now.
- Label: the geometric one of the second version, **with the ambiguous band cleaned**: when the production radius
  lies within the radial span of surface k itself (barrel layer 1: 2.5–3.75 cm; the others to be measured the same
  way from the cluster table), label "beyond k" by whether the particle has an own cluster on k. Study tier only;
  on the slim tier, leave such tracks out of the loss for that boundary.
- Outputs per track: q_k = P(beyond the k-th crossed surface), made non-increasing in k by a running minimum; from
  them the class probabilities and the radius range exactly as now (`radius_range` unchanged apart from never
  assigning probability to a class the track does not have).
- Auxiliary output, same inputs: P(the innermost accepted hit is the particle's own). Label from `selHitClass`, both
  tiers.
- Tracks without a particle: see the decision in section 9.

### 7.2 Inputs (stored columns only, both tiers)

Track level: the 38 head inputs, fitted |d0|, |d0|/σ(d0), the number of crossed surfaces, the track's |η|.
One model, no split at |d0| = 0.02 cm.

Relative to boundary k:
- its index, barrel or disc, crossing radius;
- on surface k and on the next surface out: accepted or not; if accepted |pull_x|, |pull_y|, |pull_α|, |pull_β|,
  the four χ² increments, the ranking χ², the runner-up margin, candidates in the window, the running projection
  uncertainty in x and y; if not accepted, the skip price where present;
- over the surfaces inside k: number crossed, number with an accepted hit, the largest and the summed position χ²
  increment, the largest and the summed angle χ² increment;
- over the surfaces outside k: the same four summaries, and the number of consecutive surfaces with an accepted hit
  starting at k.

No signed pull, no residual in cm.

### 7.3 Metrics

Section 4, items 1–5 and 7; event bootstrap; spread over trials on each quoted number.

### 7.4 Minimal first experiment, and what it costs

Stage 1 — **no new scan, no new refit, no CMSSW.** Study tier, the existing 1,150-event sample and split, files 4
and 6 left out as now.

1. Re-score the stored second-version models with the figures of merit of section 4 (minutes).
2. Train the per-boundary model of 7.1–7.2 and, as controls on the same tracks and metrics, the second version as
   it is and the second version with only the inputs changed (absolute pulls, χ² increments, one model). The
   second version's own trainings took 3 and 2 minutes in the lane; these are the same size.
3. The tagger test of section 5 (about one hour in the lane by the second report's estimate), independent of 1–2.

Stage 2 — **the slim tagger tier as training sample** (no new production; the label and the per-surface columns
are there, including the outer-tracker-only projection, which then becomes an input). About seven times the
tracks. Needs out-of-fold head outputs for the tagger (the pair finder already does this with five folds), since
the tagger reads the same events. Cost: caching the per-surface inputs for 87–90 files per detector scenario and
five trainings each; I did not time it.

Stage 3 — **only if stage 1 or 2 shows the "where" figures limited by missing information**: one more pass of the
Python replay of the refit ("implemented now" only, the 15 files of the enlarged sample, three detector scenarios,
both collections) with two additions to its per-surface record: (a) fitted d0, z0 and their uncertainties after
each update; (b) on a surface with nothing accepted, the nearest cluster to the running projection in units of its
uncertainty, with its angle agreement, searched in a window wider than the refit's. The replay and its per-surface
record exist (`ext_scan.py`, scan versions for the per-surface record); I did not measure how long a pass takes and
did not read the replay code beyond its description. A CMSSW re-run with new refit-hit columns is needed only to
carry (a) and (b) to the slim tier, and should wait for stage 3 to show they pay.

## 8. Defects found

Declared before ranking: *material* = changes a conclusion of the reports or limits the stated goal; *minor* =
should be corrected or documented, changes no conclusion.

Material:

1. The figure of merit "displaced against produced inside 1 cm at 1 % / 0.1 %" cannot show the value of
   per-surface inputs and does not measure "past the first surface" (3.3, 4). The reading "the hit pattern does not
   help to see *that* a track is displaced" is true only for this figure.
2. The headline "most probable class is the true one for 80–88 %" is conditional on displaced; unconditionally
   14–53 % of displaced AAAA test tracks get their class and 46–71 % are assigned to class 0 (4).
3. No information on clusters that were not accepted, and no measure of how meaningful an empty window is; the
   outer-tracker-only projection is empty in the study-tier files the heads are trained on (3.1, 3.2).
4. Label ambiguity at the surfaces: a nominal radius is used for surfaces about 1 cm thick in radius, where
   material-interaction tracks are produced; about 11 % of displaced labels disagree with the own-cluster truth
   (2.1).
5. The cap on the classes merges 25–37 % of displaced tracks in AAAA and AAAI (2.3; the second report lists it as a
   choice to weigh).
6. Extended collection: 23 % of the tracks (no particle) are outside every quoted background rate (2.3).
7. The explanation of the lost tagger gain is presented as likely; at head level the regressed ln r is barely
   better than |d0|/σ(d0), and the loss itself is about 2 errors (5). The deciding test was not run.

Minor:

1. Signed pulls and raw residuals as tree inputs; the stored χ² increments, ranking χ², runner-up margin and skip
   price are not read (3.3).
2. Two models split at fitted |d0| = 0.02 cm although |d0| is an input; the prompt-window model has 66–217
   displaced training tracks per class (3.3).
3. Softmax can assign probability to classes a track does not have; `radius_range` puts it at 60 cm (2.3).
4. Range calibration "over all tracks" is close to automatic and is presented as a result (4).
5. Head-level errors: track bootstrap, single model, 0.1 % point set by about 36 tracks (4).
6. "Files 4 and 6 are read by nothing here" — they are opened to build caches and masked afterwards (3.4).
7. "No event is shared" between the head sample and the tagger sample is correct, but the two tiers reuse the same
   event identity numbers for different events; worth one line in `INVENTORY.md` (3.4).
8. Nominal acceptance (disc radii 3.1–16.1 cm, barrel half-length 20.2 cm): 0.6 % of accepted hits fall on surfaces
   called not crossed and are invisible to the per-surface inputs (3.4).
9. Model size not retuned when the inputs went from 40 to 104 (stated in the second report).

## 9. Decisions that belong to the physicist

1. **What "true first hits" means for the target.** Two options: (a) where the particle was produced relative to
   the surfaces (the present target; my recommendation), with "the innermost accepted hit is the particle's own" as
   a second output; (b) the first surface on which the particle left a cluster, accepting that about 70 %
   of the "starts on the second surface" class are particles from inside that missed the first surface.
2. **Forward classes.** (a) One boundary per crossed surface, up to six (my recommendation); (b) keep the cap at
   4 / 3 / 3 boundaries.
3. **Tracks without a particle on the extended collection.** (a) Keep them out of the displacement head and require
   the existing "clean" head alongside, quoting background rates over all tracks; (b) add "no particle" as an
   output of the displacement head.
4. **Tagger.** (a) Run the one-hour test first (first version's probabilities without ln r; ln r alone), then
   decide; (b) add an inside-the-first-surface output now without the test; (c) stop feeding displacement outputs
   to the tagger and keep the head for the pair finder only.
5. **Training sample.** (a) Stay on the 1,150 study-tier events for stage 1, then move to the slim tagger tier with
   out-of-fold outputs for the tagger; (b) stay on the study tier only.
6. **New records.** (a) Wait for stage 1 and 2 before any replay pass or CMSSW change (my recommendation); (b) add
   the running d0 / z0 and the nearest non-accepted cluster to the replay now.
7. **Working points to quote.** (a) 10 % and 1 % of each of the three neighbour backgrounds of section 4, item 1;
   (b) keep 1 % and 0.1 % of "produced inside 1 cm" for continuity, alongside.

## 10. Uncertainty of this review

- My counts come from 400 events (four training files) for the label and hit studies, from one file for the table
  contents, and from one detector scenario and collection (AAAA, prompt) for the model checks. Shares of a few per
  cent on a few hundred tracks carry errors of 2–5 points. Nothing was repeated for AAAI.
- The statement that the refit runs outside-in is inferred from the running projection uncertainties, not read
  from the refit source.
- "Different physics events under the same identity numbers" rests on five events compared.
- The cost of stages 2 and 3 is not measured.
- I did not test the recommended design; section 7 is a proposal, and its expected benefit is an argument, not a
  result.
