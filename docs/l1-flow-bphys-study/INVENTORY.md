# Truth and track tables available for a gen-particle -> L1-track model

2026-11-13. Read-only inventory of the files on hand, written for the feasibility study of a flow network
(avenue 1) and for the K0S / J/psi counting (avenue 2, `COUNTS.md` in this folder, written after this file).
Everything below was read off the files, not assumed; the checks are in
`~/smartpixels/scratch_local/l1flow/counting/` (`inv2.py` and the exploration commands of the counting scripts).

Words: a *detector scenario* is IIII (no SmartPixels layers), AAAA, AAAI or IAAA; a *quantization scenario* is one
choice of SmartPixels output bits. Truth columns are for labelling and for building training targets only; they are
never inputs of anything that runs at Level 1.

## 1. Samples

| tier | process | where | files x events per detector scenario | detector scenarios |
|---|---|---|---|---|
| study tier | TTbar, 200 pileup | `/Volumes/WDMac/smartpixels_scratch/canon_v5/spstudy_{AAAA,AAAI,IAAA}_fNN_100ev.root`, IIII in `canon_v4/` | 10 x 100 = 1,000 | 4 |
| study tier | H -> tau tau, 200 pileup | `canon_v5/htt/spstudy_{IIII,AAAA,AAAI,IAAA}_htt_fNN.root` | 7 x 50 = 350 | 4 |
| slim tagger tier | TTbar (RelValTTbar_14TeV), 200 pileup | `/Volumes/NJM256GBSD/smartpixels/slimtaggertier/RelValTTbar_14TeV/slimtaggertier_slimtaggertier_SP<scenario>_RelValTTbar_14TeV/<timestamp>/0000/taggertier_N.root` | IIII 90, AAAA 87, AAAI 88, IAAA 90 files x 100 | 4 |

- The 1,000 study-tier TTbar events are the same events in the four detector scenarios (checked: 1,000 common
  (run, lumi, event) identities), in a different order per scenario: pair by (run, lumi, event), never by position.
- Slim tier: 8,500 events are common to the four detector scenarios (frozen inventory of the tagger study,
  `slimtier.py`); the file number N does not identify the same events in another scenario.
- A study-tier file of 100 events is 1.5-2 GB; a slim-tier file of 100 events is about 38 MB.

## 2. Generator-level table: `GenPart` (both tiers, identical columns)

- **Pruned**: the table doc is "interesting gen particles", about 49 entries per event. Hard interaction only (no
  pileup particles).
- Columns (14): `pdgId`, `status`, `statusFlags` (the usual 15 bits: isPrompt, isHardProcess, fromHardProcess,
  isFirstCopy, isLastCopy, ...), `genPartIdxMother` (index of the mother inside `GenPart`), `pt`, `eta`, `phi`,
  `mass`, production vertex `vertX`, `vertY`, `vertZ` (cm), `lXY`, `dXY`, `iso`.
- What is kept: the hard process (top, W, b, their radiation), **b and c hadrons** (B0, B+, B_s, D mesons, ...),
  **J/psi**, leptons with their mothers (muons from B, D, W, tau are there with the mother index), photons and a few
  pi0 / eta.
- **What is not kept: K0S, K0L, Lambda and nearly all light hadrons.** In 100 TTbar events there is no entry with
  pdgId 310, 130 or 3122. A K0S therefore cannot be counted from `GenPart` in either tier.
- Event-level: `GenVtx_x/y/z/t0` (position of the hard-interaction vertex), `Pileup_nPU`, `Pileup_nTrueInt`,
  `GenJet` (with `hadronFlavour`, `nBHadrons`), `GenVisTau`.

## 3. Tracking particles: `L1TTP` (study tier only; **dropped in the slim tier**)

- About 132,000 entries per event. Selection (table doc): charged with |p| > 1 GeV, or linked by the truth
  associations to a stub, a track or a cluster written in the file. All bunch crossings of the pileup simulation are
  in it (`bx` from -3 to +3).
- Columns (16): `pdgId`, `charge`, `pt`, `eta`, `phi` (at production), production vertex `vx`, `vy`, `vz` (cm),
  helix parameters at the point of closest approach to the beamline `d0`, `z0`, `phi0` (same sign convention as the
  L1 track d0), `bx`, `evt` (`bx` = 0 and `evt` = 0 is the hard interaction; `evt` > 0 a pileup interaction),
  `genPartIdx`, `genFromB`, `genFromC`.
- `genPartIdx`: >= 0 the `GenPart` index of this particle; -1 no generator particle (pileup, or made by GEANT);
  -2 a generator particle with no kept ancestor; <= -3 the particle itself was pruned and its nearest kept ancestor
  is `GenPart` index (-3 - genPartIdx).
- **There is no parent index and no decay (end) vertex.** A tracking particle knows where it was made, not what
  made it and not where it ended.
- `genFromB` / `genFromC` ("a b / c hadron among the generator ancestors") are filled for generator particles only.
  They are **not propagated to GEANT-made particles**: of 30,418 pions from K0S decays (20 events) none has
  `genFromB` set and all have `genPartIdx` = -1.

### K0S and their pions

- **The pions of K0S -> pi+ pi- are made by GEANT, not by the generator** (c tau = 2.68 cm is beyond the
  generator's decay limit). They are absent from `GenPart` and visible only as tracking particles.
- They carry the production vertex (= the K0S decay vertex) but no link to the K0S. The K0S is recovered by
  pairing: one pi+ and one pi- of the same (`bx`, `evt`) with bit-identical production vertex and an invariant mass
  at the K0S mass. With truth momenta the peak is 3 keV wide (all pairs within 0.003 MeV of each other), and in a
  +-2 MeV window the content is 30,373 against about 40 in the neighbouring 2 MeV on either side, so the pairing is
  essentially free of background (the remainder are nuclear-interaction and Lambda-like vertices).
- Completeness of that pairing: a pion with |p| < 1 GeV is in the table only if it left a stub or cluster, so K0S
  with a soft pion are partly missing. **Complete populations: any K0S with both pions above |p| = 1 GeV, hence
  everything with both pions above pT = 2 GeV.** "All K0S" (including K0S -> pi0 pi0 and K0S that reach the
  calorimeter) is not countable from these files.
- A neutral K0S tracking particle of its own (pdgId 310) exists for a minority only (about 98 per event, against
  about 1,500 reconstructed K0S -> pi+ pi- per event; for the hard interaction 28 against 120 in 20 events). When
  present it gives the K0S production vertex and, through `genPartIdx` <= -3, its nearest kept generator ancestor
  (for example the b hadron). **For most K0S the ancestry (from a b hadron or not) is therefore not available**;
  what is always available is hard interaction versus pileup, from (`bx`, `evt`) of the pions.
- Slim tier: no `L1TTP`, so no denominators for K0S pions at all. A K0S is visible there only when **both** pions
  were reconstructed as L1 tracks (the tracks carry the production vertex of their matched particle, section 4).

### J/psi and their muons

- J/psi and the muons of J/psi -> mu mu are generator particles: in `GenPart` in both tiers, with mother index,
  ancestry up to the b hadron and production vertex. Prompt versus from-b is read from the mother chain.
- In the study tier the muon's tracking particle is the `L1TTP` entry with `genPartIdx` equal to the muon's
  `GenPart` index. In the slim tier the muon is linked to a track by comparing the track's stored truth
  kinematics (`tp_pt`, `tp_eta`, `tp_phi`, `tpPdgId`) with the `GenPart` muon.

## 4. How a truth particle links to an L1 track

Four track tables, same columns in the prompt and the extended (displaced-capable) chain. The stored minimum track
pT is 1.95 GeV in both chains.

| table | chain | what it is | truth link |
|---|---|---|---|
| `L1TTrack` | prompt (baseline, 5-parameter fit) | outer-tracker track | `tpIdx`, `genuine`, `looselyGenuine`, `tpFromHardInteraction`, `tpPdgId`, and a copy of the matched particle: `tp_pt`, `tp_eta`, `tp_phi`, `tp_phi0`, `tp_tanL`, `tp_charge`, `tp_d0`, `tp_z0`, `tp_vx`, `tp_vy`, `tp_vz` (slim tier also `tp_rInv`) |
| `L1TExtTrack` | extended | outer-tracker track, displaced-capable | the same columns |
| `L1TSmartPixelsTrack` | prompt | SmartPixels refit of an `L1TTrack` entry | `l1TrackIdx` (index of the outer-tracker track it was built from), its own `tpIdx`, `tpNOTClusters`, `tpNITClusters`; slim tier also `otGenuine`, `otLooselyGenuine` |
| `L1TSmartPixelsExtTrack` | extended | SmartPixels refit of an `L1TExtTrack` entry | the same |

- **Outer-tracker tracks** (`L1TTrack_tpIdx`, `L1TExtTrack_tpIdx`): the standard track-trigger association
  (`TTTrackAssociationMap::findTrackingParticlePtr`): set when one tracking particle contributes to every stub
  except at most one ("loosely genuine"). Value: index in `L1TTP` (>= 0), -1 not matched.
- **SmartPixels tracks** (`L1TSmartPixels[Ext]Track_tpIdx`): a different definition under the same name: the
  tracking particle owning more than half of the track's cluster weight (each outer-tracker stub 1, each accepted
  SmartPixels cluster 1). `tpNITClusters` says how many of the accepted SmartPixels hits belong to that particle.
  The plain route from a truth particle to its refit track is: particle -> outer-tracker track by `tpIdx` ->
  SmartPixels track with `l1TrackIdx` equal to that track.
- SmartPixels refit content per track: `spixRefitPerformed`, `spixNAcceptedHits`, `spixLayerHitMask`
  (bits 0-3 barrel layers 1-4, bits 4-7 discs 1-4), `spixNCrossings`, chi2 terms, covariance. In IIII the
  SmartPixels track tables are pass-through copies without the refit columns.
- **Slim tier**: `tpIdx` is still filled (98.6 % of prompt tracks >= 0) but `L1TTP` is not written, so it only
  says "these two objects share a particle"; the particle's kinematics and vertex come from the `tp_*` copies on the
  outer-tracker track. What cannot be done there: any count of particles that did **not** make a track
  (efficiency denominators), except for generator particles in `GenPart` (muons from J/psi, yes; pions from K0S,
  no).
- Study tier only: per-hit truth as well — `L1TOTStub_tpIdx` / `tpIdxInner` / `tpIdxOuter`,
  `L1TSmartPixelsCluster_tpIdx` (dominant charge contributor) with the true incidence angles, and
  `L1TSmartPixels[Ext]RefitHit` (one entry per layer crossing of a track, with the selected cluster and its truth
  class). So "how many SmartPixels clusters did this pion leave, whether or not a track picked them up" is
  countable in the study tier.
- The slim tier's own marker lists what it drops relative to the study tier: `L1TSmartPixelsCluster`, `L1TTP`,
  `L1TOTStub`, `L1TOTStubDTC`. Everything else (both chains, refit hits, PUPPI candidates, jets, `GenPart`,
  `GenJet`) is in both.

## 5. Where the SmartPixels layers are

Measured from the cluster positions in a study-tier file (`L1TSmartPixelsCluster_globalR` / `globalZ` by surface);
the tilt and overlap of the modules give each barrel layer a spread of about 1 cm in radius.

| surface | position |
|---|---|
| barrel layer 1 | r = 2.85 cm (2.75-3.75), \|z\| < 20 cm |
| barrel layer 2 | r = 5.95 cm |
| barrel layer 3 | r = 10.3 cm |
| barrel layer 4 | r = 14.5 cm |
| discs 1-4 | \|z\| = 25.6, 32.6, 41.6, 53.0 cm, r from 3.2 to 15.7 cm |

Letter k of a detector scenario switches barrel layer k and disc k together: AAAI has layers 1-3, IAAA layers 2-4.
A pion made at a transverse radius beyond 14.5 cm (and outside the disc acceptance) can have no SmartPixels hit in
any scenario; beyond 2.85 cm it has lost layer 1. With c tau = 2.68 cm most K0S of a few GeV decay beyond layer 1.

## 6. What this means for building training targets (facts, no design choice)

- Generic charged particles -> L1 track, with denominators, SmartPixels clusters and stubs: study tier,
  1,000 TTbar + 350 H -> tau tau events per detector scenario. In TTbar: 238 in-time charged tracking particles
  with pT > 2 GeV and |eta| < 2.4 per event (45 of them from the hard interaction), 238,027 in total; about
  1,300 per event when the out-of-time bunch crossings are included, but those cannot make an L1 track.
  Per species and production radius: `COUNTS.md`, section 6.
- Tracks with the truth particle's kinematics and vertex but without denominators: slim tier, 8,500 common TTbar
  events. Usable for the conditional density "track parameters given the particle and that a track was made", not
  for the efficiency.
- Decay-chain labels: J/psi and b hadrons from `GenPart` in both tiers; K0S only by pion pairing in the study
  tier (complete above the L1 threshold), or among reconstructed track pairs in the slim tier.
- SmartPixels angles in all these files are placeholders (a CNN stand-in); nothing here supports a conclusion
  about angle quality.
