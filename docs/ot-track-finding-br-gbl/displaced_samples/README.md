# Displaced samples for the OT track-finding study (phase 2, part B)

Written 2026-11-25, 23:10 CST. Nothing here was fetched by the agent; EOS is reached only by the physicist.

## What is local

No displaced sample is on the local disks (checked: the TTbar and H→ττ nanos; the CMSSW test inputs are TTbar,
HH→4b, MinBias, T1tttt). The first look uses the displaced particles of the TTbar files (`out/b2_counts.json`):
6,370 particles in 800 events of TTbar 1, 2, 3, 5, 7-10 (in time, charged, pT > 2 GeV, |η| < 2.4, 0.1 ≤ |d0| < 10 cm,
production radius < 20 cm, ≥ 4 OT stubs on ≥ 4 surfaces), median |d0| 3.8 mm, median production radius 10.7 cm
(mostly material interactions and long-lived hadron daughters; 186 are produced below 2 cm).

## Proper samples (public RelVals, the same D121 geometry, PU200)

From the public `cms-L1TK/MCsamples` lists (`RelVal_2010_D121/python/*_cfi.py`, fetched 2026-11-25). The dataset names
are read off the paths (`/store/relval/<release>/<primary>/<tier>/<processed>/...`).

| sample | dataset | files listed | use |
|---|---|---|---|
| displaced muon gun, pT 1.5-8 GeV | `/RelValDoubleMuFlatPt1p5To8Dxy100GunProducer/CMSSW_20_1_0_pre1-PU_150X_mcRun4_realistic_v1_RV302_Run4D121_PU200-v1/GEN-SIM-DIGI-RAW` | 100 | first choice: efficiency against |d0| up to the 10 cm cut |
| displaced muon gun, pT 1-100 GeV | `/RelValDoubleMuFlatPt1To100Dxy100GunProducer/CMSSW_20_1_0_pre1-PU_150X_mcRun4_realistic_v1_RV302_Run4D121_PU200-v1/GEN-SIM-DIGI-RAW` | 100 | high pT |
| displaced SUSY | `/RelValDisplacedSUSY_14TeV/CMSSW_20_0_0_patch1-PU_150X_mcRun4_realistic_v1_STD_D121_RegeneratedGS_PU_20260904_125332_RV11-v1/GEN-SIM-DIGI-RAW` | 180 | second choice: physics-like |
| displaced electron gun, pT 1.5-8 GeV | `/RelValDoubleEFlatPt1p5To8Dxy100GunProducer/CMSSW_20_1_0_pre1-PU_150X_mcRun4_realistic_v1_RV302_Run4D121_PU200-v1/GEN-SIM-DIGI-RAW` | 100 | optional (bremsstrahlung) |
| TTbar, displaced beam spot | `/RelValTTbar_14TeV/CMSSW_20_1_0_pre1-PU_150X_mcRun4_displacedBeamSpot_v1_RV307_D121_PU200-v1/GEN-SIM-DIGI-RAW` | 100 | optional (beam offset, not displaced particles) |

EOS: `/eos/cms` + each path in `<sample>.files.txt` beside this file (e.g.
`/eos/cms/store/relval/CMSSW_20_1_0_pre1/RelValDoubleMuFlatPt1p5To8Dxy100GunProducer/GEN-SIM-DIGI-RAW/PU_150X_mcRun4_realistic_v1_RV302_Run4D121_PU200-v1/2830000/05375997-4f30-4812-8d3c-85c0ec66b705.root`).

Not checked here (needs DAS or the files): the event counts, the file sizes, the generator settings of the guns (the
`Dxy100` range and its units), and whether these RelVals persist the stub tier the canon posture rebuilds from
(TTStubs, the three truth-association maps, TrackingParticles, the beam spot). `fetch_displaced_relvals.sh` checks the
last point on every fetched file.

## Steps for the physicist

1. `bash fetch_displaced_relvals.sh <dir> 2` (two files each of the two first-choice samples; `xrdfs ... stat` first
   for the sizes).
2. In the canon_v5 work area (CMSSW_20_1_0_pre1 container, cmsenv): `bash make_displaced_nano.sh <file> <out.root> 100`
   per file: canon_v5's AAAA posture (stub rebuild, extended tracks, prompt 5-parameter fit).
3. Put the nanos where the agent can read them, and say which file plays which role (training / validation / test).
