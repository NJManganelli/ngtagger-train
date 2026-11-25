# From generator-level particles to L1 tracks: feasibility of a flashsim-style model (avenue 1)

2026-11-13, written 23:30-23:55 CST (machine clock). Feasibility study with a small prototype; nothing here is a
validated or deployed model. Local only. Companions in this folder: `INVENTORY.md` (which truth tables exist and how
truth links to tracks) and `COUNTS.md` (K0S and J/psi counts; avenue 2). Code, extracted tables and prototype models:
`~/smartpixels/scratch_local/l1flow/flow/` (section 10).

Words: a *detector scenario* is IIII (no SmartPixels layers, the outer-tracker track only), AAAA, AAAI or IAAA; a
*quantization scenario* is one choice of bits for the SmartPixels cluster outputs x / y / alpha / beta (SmartPixels
frame: x along the 50 um pitch, y along the 12.5 um pitch, beta the bending angle). *Prompt collection* = `L1TTrack`
and its SmartPixels refit `L1TSmartPixelsTrack` (the baseline); *extended collection* = `L1TExtTrack` and
`L1TSmartPixelsExtTrack` (beyond baseline). *Particle* = a simulated charged particle (tracking particle, `L1TTP`) as
the generator side of the training pairs. *OT track* = outer-tracker track. Truth is used only as a label or as
generator-side conditioning, never as a reconstruction input. The SmartPixels angles in all files are placeholders:
nothing here says anything about angle quality or detector design.

## Verdict

- **Feasible now, with the files at hand: the per-particle part.** For every generated charged particle: whether an
  L1 track exists, its five helix parameters with their tails, and the SmartPixels layer mask, for "implemented
  now", in the four detector scenarios, for the prompt and the extended collection. The prototype (one detector
  scenario, AAAA; about 3 minutes of training on 2 threads per collection) passes, in its second iteration, the
  classifier test fixed in advance: area under the curve (AUC) 0.500 on TTbar events it never trained on and 0.501
  on H->tautau for the prompt collection, 0.503 and 0.506 for the extended one (0.5 = cannot tell real from
  generated; Gaussian smearing gives 0.97). Its efficiency agrees with the real one in 142 of 144 tested bins of pT,
  |eta|, production radius, |z0| and local density (two collections, two test samples; section 8). The weakest
  point is the displaced region: 0.521-0.551 above 1 cm production radius, at the 0.55 line. The second iteration
  was designed after looking at the first one's test results, so these numbers are not a blind test.
- **Feasible with present samples but not yet built:** the six track-quality head outputs; the first-pass
  quantization scenarios (4/4/4/4, 6/6/0/4, 6/6/2/2, network float; 1,150 scanned events each); L1 tracker muons (a
  separate small model); an event around the generated signal made by overlaying real PU200 tracks (an
  approximation, section 2).
- **Not supportable with present samples:** a validated model in fine bins of the region that matters most for
  K0S pions (production radius beyond 10 cm: about 2,200-2,800 pions per radius bin per 1,000 events with
  denominators, and the SmartPixels refit attaches mostly foreign SmartPixels clusters there); quantization scenarios
  for displaced pions outside the first pass (500 scanned events each); generated pileup, fakes, PUPPI candidates
  and jets; and any statement about the exclusive B -> J/psi K0S signal itself, which is absent from the files
  (COUNTS.md section 4) and needs one small dedicated validation sample through the full chain.

## Recommended first stage, and its cost

**Stage 1: "unquantized, no cluster limit", prompt collection, the four detector scenarios, plus an overlay.**

1. One existence model per collection, shared by the four detector scenarios: the OT tracks are bit-identical in
   IIII, AAAA, AAAI and IAAA for the same particle (checked on two files: same matched particles, parameters equal
   to 0.0, prompt and extended). Classes 0 / 1 / 2 or more tracks (duplicates: 5.8 % of matched particles in the
   prompt collection, 9.7 % in the extended one). Boosted trees on generator-side quantities including the particle's
   crossing points with the SmartPixels surfaces. Trained on the study tier (1,000 TTbar + 350 H->tautau events),
   the only tier with particle denominators.
2. The OT-track model (this is IIII), shared.
3. Per SmartPixels detector scenario: the layer-mask model (bit by bit) and the refit flow, conditioned on the
   generated OT track, so that one generated particle gets four detector-scenario tracks that share their OT track
   as in the files and detector-scenario differences can be read pairwise, as in the existing studies. (Not
   prototyped: the prototype models the delivered track directly from the particle.)
4. Outputs: five helix parameters, the five covariance diagonals, layer mask, refit flag. No heads yet.
5. Overlay: real slim-tier events (8,500, the same events in the four detector scenarios) with their
   hard-interaction tracks removed, plus the generated tracks; the L1 primary vertex recomputed in Python.
6. Validation of section 5, including the end-to-end closure on TTbar and H->tautau.

Cost: about 2-3 days of agent work. CPU, measured on the prototype and scaled (2 threads): extraction of the study
tier 10 minutes (done), of the slim tier about 10 minutes per detector scenario; per flow on the slim tier's 1.45
million matched tracks about 35-40 s per epoch, 25-40 minutes per flow, four flows 2-3 hours (about 1 hour once
more threads are free); trees a few minutes; validation about 1 hour. Models of 0.25-1 million parameters, 1-5 MB
each. No new production. Disk: the slim-tier extraction (1-2 GB) must go to WDMac, not the internal disk.

## Main risks, ranked (details in section 7)

1. The displaced region that the K0S pions populate (median decay radius 27.5 cm for K0S with both pions above
   threshold, COUNTS.md): few examples, and a non-Gaussian, detector-scenario-dependent response.
2. The event around the signal (pileup tracks, fakes, primary vertex) can only be approximated by an overlay.
3. Muons: the J/psi needs L1 tracker muons; in these PU200 TTbar events 71 % of the loosest tracker muons sit on a
   hadron's track. A separate model is needed, and J/psi muons themselves number 25 in 8,500 events.
4. The choice of how to produce the heads decides whether the validated quantization-scenario parametrization can
   be reused (section 3).
5. Transfer from TTbar to B decays (softer, less dense): passes the H->tautau test here; a B-specific check needs
   the small dedicated sample.

## Open decisions for the physicist

1. **Stage 1 as above**, or start directly with the extended collection (the one that keeps K0S pions: 69 % against
   41 % of pions made at 10-20 cm get a track), or both at once (twice the training time).
2. **Heads**: (a) generated directly by the flow as six more outputs (cheap; tied to one head set; cannot be
   composed with the existing quantization-scenario parametrization), or (b) head inputs generated or taken from a
   matched real track and the real head models evaluated (consistent with any retrained head set, composable;
   harder). Section 1d.
3. **Quantization scenarios**: (a) a flow per detector scenario with the quantization scenario as a label, trained
   on the enlarged scans (first pass only, 1,150 events), or (b) the "unquantized, no cluster limit" flow composed with the
   existing parametrization (all 64 sub-area quantization scenarios, prompt population; needs heads option b).
   Section 3.
4. **Overlay source**: TTbar or H->tautau events with the hard-interaction tracks removed (available now; fakes
   carry the hard process: 59 against 48 unmatched extended tracks per event), or a new PU200-only sample.
5. **New productions** (only you can make them; none needed for stage 1): a slim-tier-like production that keeps a
   reduced tracking-particle table for efficiency denominators; a PU200-only sample for the overlay; a small
   B -> J/psi K0S sample through the full chain for the final validation (section 6).
6. **Pass criteria** of section 5: a proposal, to be fixed by you before stage 1 is run; which failures are
   material (block use) and which are minor (documented).
7. **Target mode**: B0 -> J/psi K0S (favoured, about 4.4e-4) or B_s -> J/psi K0S (Cabibbo-suppressed, about
   1.9e-5); for this avenue it changes nothing in the model (per-particle), only the generated kinematics.

---

## 1. Formulation

What is modelled is the response to one charged particle, given its generator-level properties g: pT, eta, phi,
charge, type (pion, kaon, proton, electron, muon), production vertex (transverse radius, z), the helix d0 and z0 at
the beamline, the straight-line crossing points with the eight SmartPixels surfaces, and a measure of the local
environment. For a newly generated B event, g is computed from the generator record with the same helix convention
as the tracking particles (a few lines of helix arithmetic; the K0S decay must be performed at generator level, see
section 6). The joint response factorises into a chain, each step conditioned on g and on the steps before it:

| step | what | model class (prototype) | flashsim analogue |
|---|---|---|---|
| a | number of OT tracks: 0 / 1 / 2 or more | classifier (boosted trees) | efficiency network per object type |
| c | SmartPixels layer mask (8 bits), refit flag | autoregressive classifier, bit by bit | discrete variables dequantized inside the flow |
| b | five helix residuals, with tails | conditional neural spline flow | conditional flow (normalizing flow, later flow matching) |
| d | six head outputs | flow outputs, or real heads on generated inputs | tagger outputs generated as flow variables |
| e | correlations between tracks of one event | not modelled (independent draws) | per-object, event-level conditioning only (as far as I know) |

### 1a. Whether a track exists

The efficiency is not a simple function: it depends on pT (turn-on: 0.3 % at 1.5-1.8 GeV, 19 % at 1.8-2.0, 60 % at
2.0-2.2 GeV), |z0| (69 % below 5 cm, 37 % at 10-15 cm, below 2 % beyond 15 cm), particle type (pions 78 %, kaons
81 %, protons 64 %, electrons 10 %, muons 63 %, for pT > 2 GeV and |eta| < 2.4, hard interaction and pileup), and
above all on the production radius: for pions 83-85 % up to 2 cm, then 72 / 63 / 41 / 20 % at 2-5 / 5-10 / 10-20 /
20-40 cm in the prompt collection, 78 / 77 / 69 / 53 % in the extended one, and nothing beyond 40 cm (figure). The
local density matters less (68 % with 4-8 other particles within dR < 0.3, 60 % with more than 16). Pileup is fixed
(PU200) in every sample, so it cannot be a conditioning variable; its average effect is inside the model.

![pions vs production radius](figures_flow/census_pions_vs_radius.png)

Duplicates (two tracks for one particle) are 5.8 % (prompt) and 9.7 % (extended) of matched particles; the
existence model therefore has three classes, and the second track is a second draw of the track model (prototype:
not done).

### 1b. The track parameters given that a track exists

Targets: the residuals of 1/R (relative), phi0, tanL, z0 and d0 between the delivered track (the SmartPixels refit
where it ran, the OT pass-through otherwise) and the particle. They are scaled by the 68 % width of their (pT,
|eta|) bin, a deterministic function of the particle, and compressed with asinh, so a flow on a bounded range can
carry tails of a hundred widths (wrong clusters, wrong stubs). The scaled residuals are not Gaussian: a binned
Gaussian with the right 68 % width is separated from the real tracks at AUC 0.97. The flow reproduces the core and
the tails (figure in section 8), including the long z0 and d0 tails of the forward and displaced tracks.

The refit for particles born beyond barrel layer 1 is a different regime (COUNTS.md section 5): at 10-30 cm the
SmartPixels refit accepts 1.3 clusters per track of which 0.3 are the pion's own, and its d0 is worse than the OT
track's. The model must learn this mixture; it does so through the production radius, the crossing points and the
layer mask in its conditioning.

### 1c. Discrete outcomes

The layer mask takes 83 distinct values in AAAA on the training files (the most frequent, "barrel layers 1-4", is
about 39 %; the 31 most frequent cover 96 %). The refit flag is
almost always set (AAAA 99.95 %, IAAA 99.5 % of matched particles). In the first prototype iteration a softmax over
the 31 most frequent masks plus "other" underfitted (classifier on the mask alone 0.70); an autoregressive model,
one boosted-tree classifier per bit given the particle and the earlier bits, gives 0.501, with every sampled mask a
legal 8-bit word. The flow is then conditioned on the mask (as bits and their count). Flashsim dequantizes integer
variables and lets the flow generate them; the explicit discrete step is the better fit here because the mask
selects qualitatively different residual shapes and must be exactly legal.

### 1d. The six head outputs

The heads (P(clean) and the predicted log widths of the d0, z0, tanL, 1/R, phi residuals) are boosted trees on 38
inputs: 13 from the OT track and 25 from the refit, among them integer counts, chi2 sums and the per-hit aggregates,
with -999 for "missing". Options:

- **Direct**: the flow generates the six outputs jointly with the residuals (11 dimensions). The joint density
  carries the correlation between "how wrong the track is" and "what the heads say", which is what failed when the
  first parametrization drew head outputs from tables per track class with a scatter unrelated to the track's own
  residual (classifier 0.88-0.94). Cheap. But
  the outputs belong to one head set; every retrained head set (per detector scenario, per quantization scenario)
  needs its own flow, and nothing downstream can re-evaluate the heads.
- **Inputs, real heads**: generate the 38 inputs (or take them from a real training track matched to the generated
  one in particle and residual: a donor) and evaluate the real head models. Exactly what the existing
  parametrization does (version 2: head inputs emulated per track, real heads evaluated; classifier 0.55-0.65
  against 0.88-0.94 for version 1). Consistent with any head set, and it produces the record the parametrization
  needs (section 3). Harder: a 38-dimensional mixed record; the parametrization's own experience is that even with
  trees the emulated inputs as a whole stay separable (0.71-0.84) while the head outputs built from them pass.

Recommendation: decide by the same classifier test on (parameters + heads) as the parametrization; build the direct
form first only if heads are needed before quantization scenarios.

### 1e. Correlations between tracks

Every track is drawn independently given its particle. Measured on the files (AAAA, prompt):

| dR between two particles | pairs (test files) | P(both tracked) observed / independent model | rank correlation of the two d0 residuals | of the two z0 residuals |
|---|---|---|---|---|
| < 0.005 | 31 | 1.07 ± 0.25 | 0.04 ± 0.09 | -0.16 ± 0.09 |
| 0.005-0.01 | 113 | 1.02 ± 0.12 | -0.04 ± 0.05 | -0.13 ± 0.05 |
| 0.01-0.02 | 444 | 1.00 ± 0.06 | 0.01 ± 0.03 | -0.03 ± 0.03 |
| 0.02-0.05 | 2,648 | 0.98 ± 0.02 | 0.01 ± 0.01 | 0.01 ± 0.01 |
| 0.05-0.1 | 6,916 | 1.00 ± 0.02 | 0.01 ± 0.01 | 0.01 ± 0.01 |
| 0.1-0.4 | 76,026 | 1.008 ± 0.005 | 0.000 ± 0.004 | 0.000 ± 0.004 |

(Efficiency ratio: TTbar test files with the prototype's existence model; H->tautau gives the same within errors.
Rank correlations: all ten TTbar files, both particles tracked.) Above dR = 0.01 the independent model is right
within the precision available; below 0.01 there is a hint of anti-correlated z0 residuals (2.5 sd) and too few
pairs to say more. Separately, the parametrization measured that tracks of one jet change their clusters together
1.4-2.2 times more often than independent tracks when the quantization scenario changes. For B -> J/psi K0S the two
muons and the two pions are mostly further apart than 0.01; an event-level or pair-level term is a later
refinement, not a stage-1 item.

### How flashsim does the analogous things (from my knowledge; uncertain points flagged)

FlashSim (CMS; Vaselli, Rizzi and others, 2023-2024) produces NanoAOD-level reconstructed objects directly from
generator-level objects:
- per object type, a conditional generative model maps the matched generator object (kinematics, flavour) plus a
  few event-level variables (pileup-related) to the vector of reconstructed variables, including tagger outputs;
- the first version used normalizing flows (masked autoregressive flows with rational-quadratic splines); the later
  one continuous normalizing flows trained by flow matching, with better fidelity on many correlated variables;
- whether a generator object is reconstructed is decided by a separate classifier ("efficiency network"), before
  the flow;
- integer and spiky variables are dequantized (noise added for training, rounded back after generation), with
  variable-specific preprocessing;
- validation by one- and two-dimensional distributions, correlations, analysis-level comparisons, and classifier
  tests; the gain is several orders of magnitude in time; "oversampling" (several reconstructions of one generator
  event) is used with care for the induced correlations.

Not sure (not checked; no network was used): how reconstructed objects without a generator partner (fakes) are
generated in each version; whether any version models object-object correlations beyond event-level conditioning;
the exact architecture sizes. The differences that matter here: flashsim was trained on large official samples of
offline objects; this model has 1,350 events with particle denominators and 8,500 without, and the objects are L1
tracks whose surroundings (pileup tracks, vertex) feed the next trigger step.

## 2. What generation does not give, and the overlay

Per event (study tier, AAAA; the OT tracks are the same in every detector scenario):

| | TTbar | H->tautau |
|---|---|---|
| prompt tracks | 187.7 | 174.0 |
| ... from the hard interaction | 27.8 | 12.3 |
| ... from in-time pileup | 157.0 | 159.3 |
| ... without a matched particle | 2.8 | 2.4 |
| extended tracks | 261.1 | 235.4 |
| ... from the hard interaction | 31.9 | 13.9 |
| ... from in-time pileup | 170.2 | 173.6 |
| ... without a matched particle | 59.0 | 47.9 |

A per-particle model of the signal generates 10-15 % of an event's tracks. Missing:

- **Pileup tracks** (157-160 per event, nearly independent of the hard process) and **fakes** (prompt: 1.5 % of
  tracks; extended: 23 %, and they grow with the hard-event activity). Both are needed for combinatorial background,
  isolation, vertexing, and anything downstream (track jets, PUPPI).
- **The L1 primary vertex.** It is computed from all tracks; for a soft B event I expect it to be a pileup vertex
  often (not measured here).
  It must be recomputed on the overlaid set (the fast-histogram vertex finder is simple to emulate in Python).
- **PUPPI candidates, jets, calorimeter objects**: built from tracks and calorimeter clusters; not generated, not
  re-derivable from an overlay without a calorimeter model. Out of scope.
- **Muon-system objects.** The files have `L1gmtTkMuon` (tracker muons), `L1gmtMuon`, the barrel / overlap / endcap
  muon track finders and displaced muons, none with a truth link. Matched by dR < 0.05 and pT within 30 % to
  particles (AAAA, 1,000 TTbar events, loosest quality, no identification cut): 3,300 tracker muons, 693 on a muon,
  2,356 on another charged particle, 251 on nothing in acceptance. Share of muons with a tracker muon, by pT: 2-3 GeV
  13 %, 3.5-4 GeV 46 %, 4-5 GeV 64 %, 5-7 GeV 68 %, 7-10 GeV 88 %, above 10 GeV 89-90 %. A J/psi study therefore
  needs its own small model: P(tracker muon | muon, its track) and P(tracker muon | hadron, its track), plus the
  quality bits; the tracker muon's kinematics are its track's. Trainable from TTbar (1,604 muons per 1,000 events
  with denominators, 9,545 muon tracks in the slim tier) — but the J/psi muons themselves are 25 in 8,500 events.
  Which track collection the tracker muons are built on in these files (I believe the prompt OT track, not the
  SmartPixels refit) should be checked in the CMSSW configuration before a model is built.

**Overlay.** Take a real event, keep its tracks that are not matched to a hard-interaction particle (pileup and
fakes), drop the others, add the generated tracks of the generated B event (all of its particles, not only the
decay products), recompute the primary vertex. The slim tier gives 8,500 such events, the same events in the four
detector scenarios, so a detector-scenario comparison sees the same pileup. Truth is used only to build the
background sample.

What the overlay misses:
- the effect of the signal on the pileup tracks and fakes (stubs or SmartPixels clusters shared or stolen, fakes
  formed with signal stubs); the effect of pileup on the signal tracks is inside the per-particle model, on average;
- occupancy limits that correlate signal and the specific pileup (track-finder truncation, the cap of three
  SmartPixels clusters per 2.4 mm sub-area);
- fakes of the right process: TTbar fakes overstate a soft B event's (59 against 48 unmatched extended tracks per
  event between TTbar and H->tautau). A PU200-only sample (neutrino gun or minimum bias) through the same chain
  would remove this; H->tautau or W->l nu events (W->l nu exists in the slim tier for the SmartPixels detector
  scenarios only: 390 AAAA files, no IIII) are softer substitutes available now;
- the TTbar event's own vertex: the generated B vertex z can be placed at the removed hard interaction's z.

## 3. Conditioning on detector scenario and quantization scenario

What changes between scenarios: the OT track never (checked), so existence and the OT part are shared; the refit
(mask, parameters, covariance, heads) changes per detector scenario and per quantization scenario. A quantization
scenario does not change which particles have an OT track.

Data that exist per quantization scenario (prompt collection, from the bits study): 500 TTbar events per detector
scenario for 64 sub-area quantization scenarios (about 95,000 prompt tracks, the same particles in every one), and
1,150 events (TTbar and H->tautau) for the four first-pass quantization scenarios; "unquantized, no cluster limit" has 8,500 + 1,350
events.

| option | supported by the data? | what it gives up |
|---|---|---|
| one flow conditioned on the four bit counts (+ detector scenario) | partly: 64 points on one-at-a-time scans and eleven 16-bit allocations; the dependence on step size is smooth, but combinations between scanned points would be interpolation, which the parametrization deliberately refuses | validity off the scanned points; tails and displaced tracks from 500 events |
| one flow per detector scenario and quantization scenario (192 flows) | statistically yes for prompt particles (the prototype trains on 112,558 tracks; one quantization scenario has about 84,000 matched tracks in acceptance), thin for displaced particles (about 10 per event) and for the efficiency | no sharing between quantization scenarios; about 192 x 3 minutes of training |
| **a flow per detector scenario with the quantization scenario as a label, for the scanned set only, trained on the enlarged scans** | yes for the first pass (1,150 events each, the same particles as "unquantized, no cluster limit") | the 60 other quantization scenarios (500 events) are thinner; labels, not interpolation |
| **"unquantized, no cluster limit" flow on the large sample, then the existing parametrization** | yes, and it reuses a validated tool (joint classifier test passes for the first-pass quantization scenarios in all three detector scenarios; 25 / 30 / 9 of 64 pass every check in AAAA / AAAI / IAAA) | the parametrization needs today's full track record (38 head inputs, covariance, OT track): the flow must generate it (heads option "inputs"); its tables come from prompt TTbar and carry the refit's prompt-seed limitation for particles born beyond layer 1 |

Recommendation: the label-conditioned flow for the first-pass quantization scenarios (cheapest route to the
quantization scenarios the jet-tagger study runs now), and the composition with the parametrization for the full
set once the head inputs exist. The two routes give independent estimates of the same quantization-scenario
tracks; their agreement is a check. Displaced particles under quantization scenarios remain thin in either route.

## 4. Training statistics

Population: in-time charged particles (hard interaction and pileup pooled; they are physically the same response),
pT > 2 GeV, |eta| < 2.4. Study tier, 1,000 TTbar events (the same in every detector scenario; "refit" = a
SmartPixels refit performed, AAAA):

| particles | number | with a prompt track | refit | with an extended track |
|---|---|---|---|---|
| all | 238,027 | 156,150 (65.6 %) | 156,072 | 163,699 (68.8 %) |
| hard interaction | 44,694 | 24,903 (55.7 %) | 24,861 | 26,861 |
| pileup | 193,333 | 131,247 (67.9 %) | 131,211 | 136,838 |
| pions | 130,214 | 101,615 | 101,572 | 105,405 |
| kaons | 36,929 | 29,848 | 29,839 | 30,433 |
| protons | 32,862 | 20,945 | 20,936 | 22,819 |
| electrons | 25,968 | 2,630 | 2,614 | 3,888 |
| muons | 1,604 | 1,015 | 1,014 | 1,054 |
| ... muons from the hard interaction | 733 | 608 | 607 | 624 |
| pT 2-3 / 3-5 / 5-10 / 10-30 / > 30 GeV | 159,276 / 54,917 / 16,446 / 6,224 / 1,164 | 103,173 / 36,782 / 10,937 / 4,408 / 850 | | 108,343 / 38,484 / 11,413 / 4,575 / 884 |
| \|eta\| 0-1.1 / 1.1-1.8 / 1.8-2.4 | 114,832 / 69,584 / 53,611 | 75,562 / 45,160 / 35,428 | | 81,236 / 46,505 / 35,958 |

Pions by production radius (the displaced region; K0S daughters = one of an identified pi+ pi- pair, both pions
with pT > 1 GeV in the table, mass within 15 MeV; a subset of COUNTS.md's 5,636, which also counts pions whose partner
is softer):

| production radius [cm] | 0-0.05 | 0.05-0.5 | 0.5-2 | 2-5 | 5-10 | 10-20 | 20-40 | > 40 |
|---|---|---|---|---|---|---|---|---|
| pions | 111,744 | 3,439 | 2,389 | 1,622 | 1,413 | 2,216 | 2,844 | 4,547 |
| ... with a prompt track | 93,144 | 2,924 | 2,007 | 1,160 | 887 | 905 | 572 | 16 |
| ... with an extended track | 94,885 | 2,987 | 2,075 | 1,258 | 1,088 | 1,533 | 1,503 | 76 |
| K0S daughters | 0 | 166 | 259 | 284 | 420 | 545 | 691 | 735 |
| ... with a prompt / extended track | | 145 / 147 | 207 / 216 | 228 / 249 | 271 / 337 | 259 / 421 | 203 / 466 | 2 / 26 |
| slim tier, 8,700 events (AAAA): pion tracks, prompt | 857,676 | 28,294 | 17,901 | 10,733 | 8,460 | 8,889 | 5,444 | 151 |
| ... extended | 909,244 | 30,372 | 19,663 | 12,389 | 11,126 | 15,734 | 14,624 | 732 |

H->tautau (350 events) adds 75,811 particles (2,329 pions at 2-40 cm). The slim tier (8,700 AAAA / 9,000 IIII
events read) has 1.45 million matched prompt tracks in acceptance in AAAA (236,030 from the hard interaction; 9,545
muon tracks) and 1.58 million extended ones, but no particle table: it trains the track model, not the
existence model.

Where the model would extrapolate when trained on TTbar and applied to B decays:
- **Displaced pions beyond 10 cm**, where the K0S pions that matter decay (78 % of K0S with both pions above
  threshold decay beyond 10 cm, 47 % beyond 30 cm, COUNTS.md): 2,200-2,800 pions per radius bin per 1,000 events with
  denominators, a few hundred with a prompt track beyond 20 cm, and beyond 40 cm essentially no tracks at all
  (nothing to learn, and nothing to generate: the efficiency there is below 2 %).
- **Muons from J/psi**: none to speak of (25); generic muons (prompt and from b and c decays, a few mm displaced)
  must stand in.
- **Kinematics**: B -> J/psi K0S produced without a top is softer than the b hadrons of TTbar (median pT 47 GeV), but
  the training population is dominated by soft particles (67 % at pT 2-3 GeV; pileup is 81 % of it), so pT is not an
  extrapolation; K0S pions above 10 GeV are few (130 in 1,000 events).
- **Environment**: a B event is less dense than a top jet; the pileup particles of the training set live in exactly
  such a soft environment, so this is interpolation. The density variable used in the prototype counts all in-time
  particles within dR < 0.3, which needs the pileup particles at application time: in stage 1 it should be replaced
  by a generator-only quantity (the generated event's own density), with pileup at its fixed average.

## 5. Validation plan (pass criteria to be fixed before stage 1 runs; proposal)

All on events not used for training: TTbar test files, H->tautau (process transfer), and the slim tier's W->l nu
events for the track model (never looked at so far). Per detector scenario and collection.

| id | test | pass |
|---|---|---|
| track 1 | classifier two-sample test (boosted trees, two folds by event) on particle quantities + layer mask + residuals (+ covariance and heads when present) | AUC <= 0.55 overall, and in each region with >= 1,000 tracks: prompt, production radius 1-10 cm, 10-40 cm, muons, \|eta\| > 1.8 |
| track 2 | 68 % width of each residual per resolution bin (pT x \|eta\| x production radius) | \|ratio - 1\| <= max(5 %, 2 sd) |
| track 3 | tails: share beyond 3 and 10 real 68 % widths | ratio within max(20 %, 2 sd) |
| track 4 | existence per bin of pT, \|eta\|, production radius, \|z0\|, type, density; duplicate share | \|difference\| <= max(0.02, 2 sd); duplicates max(0.01, 2 sd) |
| track 5 | detector-scenario differences (AAAA, AAAI, IAAA minus IIII; the purpose of the study): d0 / z0 width difference per bin, paired by particle | within max(10 % of the real difference, 2 sd) |
| pair 1 | K0S -> pi pi with both pions tracked: two-track mass at the beamline and at a fitted two-track vertex, transverse decay length residual, distance of closest approach | 68 % widths within max(10 %, 2 sd) |
| pair 2 | J/psi stand-in: opposite-charge track pairs from one b-hadron decay vertex (generator-matched), mass and vertex resolution | as pair 1 |
| pair 3 | pair efficiency vs dR (section 1e) | ratio within max(5 %, 2 sd) for dR > 0.01 |
| event 1 | end-to-end closure: real TTbar / H->tautau events with their hard-interaction tracks replaced by generated ones vs the untouched events: L1 primary vertex z residual, tracks near the vertex, track-pair vertex counts | classifier AUC <= 0.55 on the event quantities; vertex efficiency within 0.01 |
| event 2 | final, before B results are quoted: a small B -> J/psi K0S sample through the full PU200 chain, tests track 1-4 and pair 1 on it | same criteria |

Proposed split (your rule of declaring what is material): failures of track 1, track 4, track 5, pair 1 and
event 2 block use; single-bin misses of track 2 / 3 within twice the tolerance are minor and documented.

## 6. Cost and staged plan

Measured on the prototype (2 threads, CPU): flow of 232,620 parameters, 112,558 training tracks, 60 epochs in 164-187
s (2.7-3.1 s per epoch); existence trees 4-5 s on 410,679 particles; mask trees (8 classifiers) 13-14 s; evaluation
with eleven classifier tests about 50 s; peak memory 2.3 GB. MPS (Apple GPU) was not used, to stay off the running
job's resources; it is available and untested.

| stage | content | agent work | CPU (2 threads) | needs |
|---|---|---|---|---|
| 1 | section "Recommended first stage" | 2-3 days | about 4 hours | nothing new |
| 2 | covariance and heads (option chosen in 1d); the extended collection as in stage 1 | 2-3 days | about 4 hours | the prompt head models of the bits study (listed in COLLECTIONS.md) |
| 3 | quantization scenarios (section 3) | 2-4 days | 2-6 hours | enlarged scans (exist for the first pass; 5/5/3/3 running) |
| 4 | tracker-muon model, end-to-end event closure, application to a generated B sample | 3-5 days | a few hours | a generator-level B sample with the K0S decayed at generator level (the CMS default, if I recall correctly, leaves particles with c tau above 10 mm, the K0S among them, to GEANT); the validation sample of event 2 |

New productions that would help (the physicist's to make; I do not reach EOS or the grid):
1. Efficiency denominators beyond 1,350 events: a slim-tier-like production that keeps a reduced tracking-particle
   table (in time, charged, pT > 1.5 GeV, |eta| < 2.6, production vertex, d0, z0, type: about 1,500 entries per
   event) for 5,000-10,000 TTbar events in the four detector scenarios. This is what the displaced region needs.
2. A PU200-only sample (neutrino gun or minimum bias), 2,000-5,000 events, the same events in the four detector
   scenarios, for the overlay.
3. 500-1,000 events of B0 (or B_s) -> J/psi K0S through the full PU200 chain, once, for test event 2. The purpose of
   the method is to avoid this chain for production; it cannot avoid it for validation.

## 7. Risks, ranked

1. **Displaced region (high).** The K0S pions that make two L1 tracks decay mostly beyond 10 cm, where the
   efficiency falls steeply, the refit accepts mostly foreign SmartPixels clusters, and the detector-scenario
   dependence is not "more layers, better resolution". Present statistics: 2,200-2,800 pions per radius bin with
   denominators; the prototype is at the line there (above 1 cm: prompt 0.540 on 2,032 TTbar test tracks and 0.549
   on 2,863 H->tautau tracks; extended 0.521 on 2,962 and 0.551 on 4,224; real against real 0.50-0.52), and fine
   bins cannot be tested. Mitigation: the denominator production (section 6, item 1); training on the slim tier's
   8.5 times more tracks for the track model.
2. **Event context (high for background studies, low for signal efficiency).** Pileup, fakes and vertex come from an
   overlay with the approximations of section 2.
3. **Muons (medium-high for a J/psi trigger).** Tracker muons need a separate model; the hadron-on-tracker-muon rate
   (2,356 of 3,300 at the loosest quality) drives the background; J/psi muons cannot be validated in these files.
4. **Heads and quantization scenarios (medium).** The head option decides whether the validated parametrization can
   be reused; displaced particles under quantization scenarios are thin in every route.
5. **Process transfer (medium).** Passes on H->tautau (classifier 0.501 prompt / 0.506 extended, efficiency in 71
   of 72 bins), but B events are
   different again; test event 2 is the real check.
6. **Placeholder angles (certain, accepted).** Every model trained now is retrained when the real sensor angles
   arrive; the machinery carries over, which fits the strategy of building validated tools now.
7. **Track-to-track correlations (low for this decay).** Independent draws are right above dR = 0.01 within 2-6 %;
   below, unknown.
8. **In-sample design (low, prototype only).** The prototype's second iteration was designed after seeing the first
   iteration's test results; its numbers are not a blind test (section 8).

## 8. Prototype

**A prototype, not a model to use.** One detector scenario (AAAA), "unquantized, no cluster limit", the prompt collection (and the
extended collection with the same code, below). Train: TTbar study-tier files 1, 2, 3, 5, 7, 8, 9, 10 (800 events,
112,558 matched tracks with pT > 2 GeV, |eta| < 2.4 for the flow, 12,143 more for early stopping; 410,679 particles
with pT > 1.5 GeV for the existence model). Test: files 4 and 6 (200 events, 31,449 tracks). Transfer: the seven
H->tautau files (350 events, 50,681 tracks), never trained on. No flow library is installed in the pixi environment
(torch 2.13 is; zuko, nflows, normflows are not): a conditional rational-quadratic spline coupling flow (8 coupling
layers, 8 bins, 128 hidden units, 232,620 parameters) is written in plain torch (`nsf.py`, about 170 lines,
round-trip and log-determinant checked). If a library is wanted for stage 1, the one dependency to add is zuko
(not installed, by rule).

Criteria fixed before the first run (in the docstring of `proto_flow.py`): classifier AUC <= 0.55; 68 % widths
within max(5 %, 2 sd); tail shares within max(20 %, 2 sd); efficiency within max(0.02, 2 sd).

| check | 1st iteration, TTbar test | 1st, H->tautau | 2nd iteration, TTbar test | 2nd, H->tautau |
|---|---|---|---|---|
| classifier, full chain (mask sampled, then residuals) | 0.653 | 0.669 | **0.500** | **0.501** |
| classifier, residuals given the real mask | 0.505 | 0.508 | 0.502 | 0.506 |
| classifier, layer mask alone | 0.700 | 0.718 | 0.501 | 0.505 |
| classifier, full chain, production radius > 1 cm | 0.770 | 0.814 | 0.540 | 0.549 |
| ... residuals given the real mask, > 1 cm | | | 0.526 | 0.535 |
| reference: Gaussian smearing with the bin's 68 % width, given the real mask | 0.967 | 0.972 | 0.969 | 0.970 |
| reference: nearest real training track (donor), given the real mask | 0.509 | 0.507 | 0.508 | 0.507 |
| ... donor, > 1 cm | | | 0.558 | 0.615 |
| reference: real against real (two halves of the events) | 0.493 | 0.502 | 0.501 | 0.501 |
| ... > 1 cm | | | 0.507 | 0.505 |
| existence: classifier on (particle, track yes / no) | | | 0.500 | 0.500 |
| existence bins outside tolerance | 8 of 37 | 8 of 37 | **0 of 36** | **0 of 36** |
| width and tail checks outside tolerance, full chain | 9 of 70 | 6 of 70 | 5 of 90 | 2 of 90 |

The second iteration (made after seeing the first's results on both test sets) changed only the discrete steps and
the conditioning: the particle's crossing points with the eight SmartPixels surfaces and its azimuth were added,
the existence model became boosted trees, and the mask an autoregressive bit model; the flow was retrained with the
larger conditioning (164 s). The width and tail checks it still misses (TTbar test): at pT >= 5 GeV and |eta| < 1.1
the generated tracks have too few residuals beyond three widths (phi0 0.060 against 0.083, tanL 0.061 against 0.079,
d0 0.079 against 0.101; 1,727 tracks); at pT >= 5 GeV and |eta| 1.1-1.8 the 1/R width is 14 % too narrow (833
tracks); at pT 2-5 GeV and |eta| 1.8-2.4 the tanL width is 6 % too wide. Muons (209 test tracks) have 1/R and z0
widths 19 % and 25 % too wide, not significant at this size but a sign that 0.6 % of the training sample is too few
for a type-dependent response. All residual distributions: figure; numbers: `proto_AAAA_v2/proto2_report.json`.

![residual closure](figures_flow/closure_residuals_AAAA_test_ttbar.png)

![efficiency closure](figures_flow/closure_efficiency_AAAA_test_ttbar.png)

H->tautau: `figures_flow/closure_residuals_AAAA_transfer_htt.png`, `figures_flow/closure_efficiency_AAAA_transfer_htt.png`.

Reading:
- The flow is not the hard part: given the real mask it is indistinguishable from real tracks already in the first
  iteration (0.505). The discrete steps were (0.70 for the mask alone), and they were fixed by conditioning on the
  particle's geometry and by trees.
- A nearest-neighbour donor (a real training track close in particle quantities) is as good as the flow in the
  prompt bulk (0.508) but worse in the displaced region (0.558 / 0.615 against 0.526 / 0.535): where examples are
  sparse, the smooth conditional density generalises better than copying neighbours. This is the argument for a
  flow over a lookup; in the bulk either works.
- Process transfer to H->tautau costs nothing measurable at this precision.

**Pair-level check (K0S -> pi pi, both pions with a prompt track).** Two-pion mass from the track momenta at the
beamline (the same, biased, recipe for real and generated tracks; the decay vertex is not used), each pion generated
independently: TTbar, all ten files (eight trained on, so in-sample), 238 pairs: 16 / 50 / 84 % quantiles 0.430 /
0.496 / 0.562 GeV real, 0.440 / 0.496 / 0.565 GeV generated (Kolmogorov-Smirnov p = 0.98); |z0 difference| median
0.52 against 0.57 cm. H->tautau, 42 pairs: 0.454 / 0.495 / 0.538 against 0.453 / 0.500 / 0.529 GeV. A weak test (small
numbers, no vertex fit) that shows no discrepancy; test pair 1 of section 5 is the real one.

![K0S pairs](figures_flow/k0s_pairs_AAAA.png)

(The z0-difference panel folds everything beyond +-1 cm into the end bins.)

**Extended collection, same code** (`proto_AAAA_v2_ext/`; target `L1TSmartPixelsExtTrack` through `L1TExtTrack`;
118,066 training tracks, flow 190 s; run once, after the prompt results, with no change):

| check | TTbar test (32,923 tracks; 2,962 above 1 cm) | H->tautau (52,814; 4,224 above 1 cm) |
|---|---|---|
| classifier, full chain | 0.503 | 0.506 |
| classifier, residuals given the real mask | 0.507 | 0.506 |
| classifier, layer mask alone | 0.503 | 0.502 |
| classifier, full chain, production radius > 1 cm | 0.521 | **0.551** (just over 0.55: marginal by the letter) |
| ... residuals given the real mask, > 1 cm | 0.526 | 0.550 |
| reference: donor, > 1 cm | 0.562 | 0.602 |
| reference: real against real, > 1 cm | 0.519 | 0.501 |
| reference: Gaussian smearing | 0.973 | 0.974 |
| existence classifier | 0.500 | 0.500 |
| existence bins outside tolerance | 1 of 36 (density 0-2: 7 particles) | 1 of 36 (production radius 5-10 cm: 0.671 against 0.702, 1,227 particles) |
| width and tail checks outside tolerance, full chain | 4 of 90 | 1 of 90 |

At production radius 5-40 cm the real 68 % widths are 1.2 mm in d0 and 3.6 mm in z0 (the refit's foreign-cluster
regime); the generated widths are 10 % and 5 % wider (TTbar test), 7 % and 4 % (H->tautau), within the tolerance at
these sizes. The residuals there are two-humped in the scaled variable (large residuals of either sign), and the flow
reproduces that shape (figure).

![extended collection, displaced and muons](figures_flow/closure_residuals_AAAA_ext_displaced.png)

Training time used in total: 9.8 minutes (first iteration 3.3, second 3.0, extended collection 3.5), within the
20-minute limit; every process at 2 threads and at most 2.3 GB.

## 9. Verified, assumed, and choices I settled

Verified on the files:
- The tracking-particle table is identical in the four detector scenarios, and so are the OT tracks (prompt and
  extended) of each particle (parameters equal to 0.0 on files 5 and 9, paired by event and particle index).
- The slim tier has no tracking-particle table (also INVENTORY.md); its tracks carry their particle's kinematics and
  vertex.
- |1/R| x pT = 0.0114257 GeV/cm on every track (spread 1e-9), the sign of 1/R follows the charge (99.99 %).
- No out-of-time particle has a track (0 per event).

Assumed or from memory (not checked): the flashsim details flagged in section 1; that tracker muons are built on
the prompt OT track; that the CMS generator default leaves the K0S decay to GEANT (consistent with INVENTORY.md:
the K0S pions here are GEANT-made).

Choices I made that you may want to weigh:
- **Hard interaction and pileup pooled** in training (pileup is 81 % of the particles). The alternative, hard
  interaction only, has five times fewer examples; the response to a particle should not depend on which interaction
  made it, but the environment does, and that is in the conditioning.
- **Target = the delivered track** (refit where it ran, OT pass-through otherwise), not the OT track and the refit
  separately; stage 1 proposes the chained form.
- **Particle-to-track link** = the standard loosely-genuine OT association; with duplicates, the track closest in
  1/pT. Duplicates and fakes are not modelled in the prototype.
- **Residual scale** = the 68 % width of the particle's (pT, |eta|) bin, then asinh; another choice (learned scale)
  could matter in the displaced region.
- **Density variable** uses all in-time particles (section 4: to be replaced in stage 1).
- **Second iteration designed on the test sets**: the improvement from 0.653 to 0.500 is real but not blind; the
  W->l nu slim-tier events remain unseen for a blind check of the track model.
- **Classifier test features** = the model's own conditioning plus its outputs. A stricter version would add
  quantities the model was not given (for example hard interaction vs pileup); not run.
- **Extraction cuts**: in-time charged particles with pT > 1 GeV and |eta| < 3 (all later cuts are inside this).
- Internal-disk use: 0.53 GB (extraction tables 0.49 GB); free space went from 18 to 15 GB during the session, mostly
  from other jobs; above the 12 GB stop rule.

## 10. Files

| path | content |
|---|---|
| `~/smartpixels/doc-archive/l1-flow-bphys-study/FEASIBILITY_flow.md` | this report |
| `~/smartpixels/doc-archive/l1-flow-bphys-study/figures_flow/` | figures |
| `~/smartpixels/scratch_local/l1flow/flow/extract_tp.py`, `run_extract.sh`, `extract.log` | particle-centric extraction of the study tier (68 files: TTbar and H->tautau, four detector scenarios) |
| `~/smartpixels/scratch_local/l1flow/flow/tp_tables/` | one table per file: particles, matched tracks of both collections, refits, per-event census |
| `~/smartpixels/scratch_local/l1flow/flow/count_stats.py`, `count_slim.py`, `stats/census.json`, `stats/slim_counts.json` | section 4 |
| `~/smartpixels/scratch_local/l1flow/flow/aux_checks.py`, `pair_eff_model.py`, `stats/aux_checks.json`, `stats/pair_eff_model.json` | sections 1e and 2 (pairs, tracker muons) |
| `~/smartpixels/scratch_local/l1flow/flow/nsf.py` | the spline flow in plain torch |
| `~/smartpixels/scratch_local/l1flow/flow/proto_flow.py`, `proto_AAAA/` | prototype, first iteration (models, report, training log) |
| `~/smartpixels/scratch_local/l1flow/flow/proto_flow2.py`, `proto_AAAA_v2/`, `proto_AAAA_v2_ext/` | prototype, second iteration, prompt and extended |
| `~/smartpixels/scratch_local/l1flow/flow/pairs_k0s.py`, `stats/k0s_pairs_AAAA.json` | K0S pair check |
| `~/smartpixels/scratch_local/l1flow/flow/plots.py`, `plot_ext_displaced.py` | figures |
