# K0S -> pi+ pi- and J/psi -> mu+ mu- in the TTbar files

2026-11-13 (written 23:15 CST, the machine's clock). First counting towards B_s -> J/psi K0S, and the sample sizes a
gen-particle -> L1-track model would have for these particles. Companion: `INVENTORY.md` (which tables exist and
how truth links to tracks). Scripts and numbers: `~/smartpixels/scratch_local/l1flow/counting/`
(`count_study.py`, `count_slim.py`, `analyze.py`, `make_counts.py`; outputs in `out/`, all tables of this file in
`out/tables.md`).

Words: *detector scenario* = IIII (no SmartPixels layers), AAAA, AAAI (barrel layer and disc 1-3), IAAA (2-4).
*Prompt chain* = `L1TTrack` + its SmartPixels refit; *extended chain* = the displaced-capable `L1TExtTrack` + its
refit. Truth is used for labelling only. SmartPixels angles in these files are placeholders: nothing here is a
statement about angle quality or detector design.

## 1. Samples used and what each can count

| | study tier | slim tagger tier |
|---|---|---|
| events (TTbar, 200 pileup) | 1,000, the same events in the four detector scenarios | 8,500 common to the four detector scenarios |
| J/psi, muons, B0, B_s (generator table) | yes | yes — **used for these counts** |
| K0S -> pi+ pi- including those without tracks | yes (pion pairs among tracking particles) — **used for these counts** | no (tracking particles dropped) |
| K0S with both pions reconstructed as tracks | yes | yes (8.5 times more) |

All truth counts were made in each detector scenario separately and are identical in the four (checked by the
script), so they are quoted once. Uncertainties on fractions are binomial (68 %).

Physics constants used: BR(K0S -> pi+ pi-) = 69.2 % (not ~60 %), BR(J/psi -> mu+ mu-) = 5.96 %, K0S c tau = 2.68 cm.

## 2. K0S (study tier, 1,000 events)

How a K0S is found: one pi+ and one pi- tracking particle from the same simulated interaction with a
bit-identical production vertex and invariant mass within 1 MeV of the K0S mass. The decay is made by GEANT, so the
pions exist only as tracking particles; the K0S itself is not in the generator table.

**What could not be counted: "all K0S".** K0S -> pi0 pi0 (30.7 %) leaves nothing in these tables, and a pion below
|p| = 1 GeV is stored only if it left a hit. The rows below "both pions |p| > 1 GeV" are complete; the first two
rows are lower bounds.

| K0S -> pi+ pi- | hard interaction | in-time pileup | out-of-time pileup (cannot make L1 tracks) |
|---|---|---|---|
| all visible (lower bound) | 6,697 = 6.7 per event | 335,774 = 336 per event | 1,242,774 |
| K0S \|eta\| < 2.4 (lower bound) | 3,683 = 3.7 per event | 128,186 = 128 per event | 179,635 |
| both pions \|p\| > 1 GeV (complete) | 4,321 = 4.3 per event | 206,929 = 207 per event | 1,241,155 |
| **both pions pT > 2 GeV and \|eta\| < 2.4** (complete) | **408 = 0.41 per event** | **275 = 0.28 per event** | 1,558 |

- 992 of 1,000 events have at least one hard-interaction K0S -> pi+ pi-; 328 events have at least one with both
  pions above the L1 threshold (258 with one, 60 with two, 10 with three).
- Dividing the visible hard-interaction count by 69.2 % gives at least 9.7 K0S per TTbar event; this is an
  inference, not a count.
- Pileup versus hard interaction: split by the simulated-interaction label of the pions (`bx` = 0 and `evt` = 0 is
  the hard interaction). **In the L1 acceptance the pileup contributes 40 % of all K0S** (275 of 683), although
  pileup K0S outnumber hard ones 50 to 1 before the pT cut: they are soft.
- Whether a K0S comes from a b hadron is **not available** for most of them (no parent link on GEANT-made pions; a
  neutral K0S tracking particle exists for 1,574 hard-interaction K0S, a set that only partly overlaps the
  reconstructed ones; 504 of them have a kept generator ancestor and 31 descend from a b hadron).

Kinematics, hard interaction (K0S pT in GeV; number of K0S -> pi+ pi-):

| K0S pT | 0-0.5 | 0.5-1 | 1-2 | 2-3 | 3-5 | 5-10 | 10-20 | 20-50 | > 50 |
|---|---|---|---|---|---|---|---|---|---|
| all visible | 1,704 | 1,812 | 1,496 | 555 | 488 | 413 | 176 | 50 | 3 |
| both pions pT > 2 GeV, \|eta\| < 2.4 | 0 | 0 | 0 | 0 | 18 | 195 | 142 | 50 | 3 |

With both pions above threshold the K0S pT is 9.5 GeV in the median (68 % between 6.0 and 17.6 GeV); the pions
themselves have pT 3.6 GeV in the median (68 % between 2.4 and 7.5 GeV; 130 of 1,470 above 10 GeV).

Transverse decay radius (share of K0S -> pi+ pi- decaying inside the radius):

| | inside 1 cm | 3 cm | 10 cm | 30 cm | 60 cm | number |
|---|---|---|---|---|---|---|
| hard interaction, all visible | 21.0 % | 45.7 % | 76.1 % | 91.8 % | 96.8 % | 6,697 |
| hard interaction, K0S \|eta\| < 2.4 | 15.0 % | 34.7 % | 64.9 % | 85.9 % | 94.3 % | 3,683 |
| **hard interaction, both pions pT > 2 GeV, \|eta\| < 2.4** | **2.2 %** | **7.1 %** | **21.8 %** | **52.7 %** | 77.2 % | 408 |
| in-time pileup, both pions pT > 2 GeV, \|eta\| < 2.4 | 2.2 % | 8.4 % | 32.4 % | 68.0 % | 89.1 % | 275 |

The SmartPixels layers are at r = 2.85, 5.95, 10.3 and 14.5 cm in the barrel (|z| < 20 cm) and at |z| = 25.6, 32.6,
41.6, 53.0 cm (r 3.2-15.7 cm) for the discs — measured from the cluster positions in the files. **The K0S that
give two pions above the L1 threshold are the fast ones, and they decay far out: 93 % beyond barrel layer 1,
78 % beyond 10 cm, 47 % beyond 30 cm** (median 27.5 cm).

![K0S decay radius and pT](k0s_radius_pt.png)

## 3. J/psi (slim tier, 8,500 events; study tier, 1,000 events)

| | slim tier, 8,500 events | study tier, 1,000 events |
|---|---|---|
| J/psi, all | 251 (in 248 events) = 0.030 per event | 30 (in 28 events) |
| from a b hadron | 215 (B+ 100, B0 77, B_s 31, b baryons 7) | 28 |
| not from a b hadron | 36 | 2 |
| J/psi \|eta\| < 2.4 | 205 | 25 |
| **J/psi -> mu+ mu-** | **18** (15 from b) | **2** (both from b) |
| J/psi -> e+ e- | 20 | 3 |
| **both muons pT > 2 GeV and \|eta\| < 2.4** | **12** (all from b) | **1** |

- 18 of 251 is 7.2 %, compatible with 5.96 % (15 expected).
- "Not from a b hadron" is read from the mother chain of the generator table: no b hadron among the ancestors.
  Those 36 are soft and forward (pT 2.2 GeV in the median); none gives two muons in acceptance.
- J/psi from b: pT 28 GeV in the median (68 % between 11.5 and 53 GeV). All J/psi, pT bins
  0-5 / 5-10 / 10-20 / 20-40 / 40-80 / > 80 GeV: 40 / 26 / 43 / 81 / 49 / 12.
- The 12 J/psi with both muons in acceptance have muon pT from 2.5 to 72 GeV (25 muons in acceptance in total,
  one J/psi having only one).

## 4. Both together, the b -> J/psi K0S chain, and B0 / B_s

| | number |
|---|---|
| study tier (1,000 events): events with a J/psi and a hard-interaction K0S -> pi+ pi- | 28 (every J/psi event) |
| ... with J/psi -> mu mu and a hard-interaction K0S -> pi+ pi- | 2 |
| ... with J/psi -> mu mu and a hard-interaction K0S with both pions above the L1 threshold | 1 |
| slim tier (8,500 events): events with J/psi -> mu mu and a hard-interaction K0S whose two pions both have a track | 1 (prompt chain), 4 (extended chain) |

Having both in one event is the rule, not a signal: nearly every TTbar event has several unrelated K0S.

**Chains actually present** (a K0S whose line of flight passes within 1 um of the decay vertex of the b hadron
that made the J/psi; the b hadrons concerned flew 0.5 to 14 mm (no cut on it), so an unrelated K0S from the primary vertex or
from a charm decay would miss by much more):

- Study tier, 1,000 events, any K0S -> pi+ pi-: **4 inclusive chains b hadron -> J/psi K0S X** among 28 J/psi from
  b (B+ twice, B0 twice). Their J/psi K0S masses are 3.70, 3.77, 3.89 and 5.10 GeV, all below the B mass: there is
  more in the decay (X is not empty). One of the four has J/psi -> mu mu, and its K0S decays at r = 82 cm.
- Slim tier, 8,500 events, K0S with both pions tracked only: 3 (prompt chain) / 5 (extended chain) inclusive
  chains, masses 3.62-4.16 GeV; one of the five has J/psi -> mu mu (a B_s-bar, muon pT 13 and 19 GeV, K0S pT
  12.8 GeV decaying at r = 20.6 cm, mass 3.79 GeV, so again not the two-body decay).
- **Exclusive two-body B0 -> J/psi K0S or B_s -> J/psi K0S (mass at the B0 or B_s mass within 30 MeV): 0 in both
  samples.** With J/psi -> mu mu and K0S -> pi+ pi- in addition: 0.
- Expected from the branching fractions, for scale: 7,819 B0 x 4.4e-4 = 3.4 B0 -> J/psi K0S and 1,683 B_s x 1.9e-5
  = 0.03 B_s -> J/psi K0S in the 8,500 events before any J/psi or K0S decay requirement, and 0.14 respectively
  0.001 with J/psi -> mu mu and K0S -> pi+ pi-. Zero observed is what is expected. (The slim-tier search sees a K0S
  only if both pions were tracked, so it would have missed most of the 3.4.)

Branching fractions, as facts for the choice of target: B_s -> J/psi K0S is the Cabibbo-suppressed mode,
BR about 1.9e-5; B0 -> J/psi K0S is the favoured one, BR about 4.4e-4 (half of B0 -> J/psi K0), a factor of about
23 larger per meson, and B0 are 4.6 times as numerous as B_s in these files. Including the two daughter decays,
7.8e-7 per B_s and 1.8e-5 per B0.

B0 and B_s in TTbar (the decaying meson, after mixing; slim tier, 8,500 events):

| | B0 | B_s |
|---|---|---|
| number | 7,819 = 0.92 per event | 1,683 = 0.20 per event |
| events with at least one | 5,912 (70 %) | 1,580 (19 %) |
| \|eta\| < 2.4 | 6,917 | 1,455 |
| pT: 16 % / median / 84 % | 19.6 / 47.0 / 87.2 GeV | 19.3 / 47.2 / 86.5 GeV |
| pT shares 0-10 / 10-20 / 20-40 / 40-80 / > 80 GeV | 6.8 / 9.7 / 24.5 / 38.8 / 20.2 % | 7.5 / 9.2 / 25.4 / 38.7 / 19.3 % |

(Study tier, 1,000 events: 881 B0 with median pT 45 GeV, 220 B_s with median pT 44 GeV.) The per-meson list
(pdgId, pT, eta) is in `out/slim_b_mesons_pdg_pt_eta.npy` for the comparison with the target process. These b
hadrons come from top decays: their pT is far above that of inclusive b production, so a B_s -> J/psi K0S sample
generated without a top will sit at the soft end of what is populated here.

## 5. Track level: pions of K0S

Match used: the pion's tracking particle -> outer-tracker track by the standard truth association (`tpIdx`) ->
the SmartPixels refit track built from that track. "Own hit" = an accepted SmartPixels hit that truly belongs to
the pion (`tpNITClusters`). Residuals are track minus truth at the point of closest approach to the beamline, as
68 % half-widths (half of the 16 %-84 % distance) in micrometres; "(n=..)" replaces a width when fewer than
20 tracks enter, and a width from fewer than about 50 tracks is a rough indication only (its uncertainty, quoted
after ±, is 1.3 x width / sqrt(n)).

The outer-tracker track is the same in the four detector scenarios (checked: identical counts), so it is given
once; the SmartPixels columns are per detector scenario and read
"share with >= 1 own hit; mean accepted hits (of which own); refit d0 / z0 half-width".

**Study tier, hard-interaction K0S, pions with pT > 2 GeV and |eta| < 2.4 — prompt chain**

| decay radius (cm) | pions | with a track | track d0 / z0 (um) | AAAA | AAAI | IAAA |
|---|---|---|---|---|---|---|
| r < 1 | 43 | 34 = 79 % (72-85) | 501 ± 112 / 2338 ± 521 | 77 ± 6 %; 3.9 (3.8); 38 ± 8 / 60 ± 13 | 77 ± 6 %; 3.2 (3.2); 38 ± 9 / 56 ± 13 | 74 ± 7 %; 2.5 (2.4); 65 ± 15 / 103 ± 23 |
| 1-3 | 89 | 78 = 88 % (84-91) | 408 ± 60 / 2082 ± 306 | 87 ± 4 %; 4.0 (4.0); 25 ± 4 / 71 ± 10 | 85 ± 4 %; 3.3 (3.2); 24 ± 4 / 74 ± 11 | 87 ± 4 %; 2.7 (2.7); 75 ± 11 / 138 ± 20 |
| 3-10 | 285 | 207 = 73 % (70-75) | 510 ± 46 / 2162 ± 195 | 68 ± 3 %; 2.5 (2.4); 80 ± 7 / 144 ± 13 | 64 ± 3 %; 2.0 (1.7); 102 ± 9 / 214 ± 19 | 66 ± 3 %; 2.1 (2.0); 81 ± 7 / 172 ± 16 |
| 10-30 | 489 | 229 = 47 % (45-49) | 1125 ± 97 / 3150 ± 271 | 16 ± 2 %; 1.3 (0.4); 1174 ± 102 / 4622 ± 401 | 4 ± 1 %; 1.2 (0.1); 1324 ± 115 / 5447 ± 473 | 15 ± 2 %; 1.0 (0.4); 1357 ± 126 / 4808 ± 446 |
| > 30 | 564 | 26 = 5 % (4-6) | 2600 ± 663 / 5464 ± 1393 | 0 %; 1.2 (0.0); 3655 ± 950 / 11605 ± 3017 | 0 %; 1.2 (0.0); 3166 ± 823 / 11588 ± 3013 | 0 %; 0.9 (0.0); 2950 ± 818 / 21885 ± 6066 |
| all | 1,470 | 574 = 39 % (38-40) | 629 ± 34 / 2621 ± 142 | 26 ± 1 %; 2.3 (1.8); 277 ± 15 / 953 ± 52 | 21 ± 1 %; 1.9 (1.3); 458 ± 25 / 1567 ± 85 | 25 ± 1 %; 1.7 (1.4); 234 ± 13 / 1023 ± 57 |

**The same — extended chain**

| decay radius (cm) | pions | with a track | track d0 / z0 (um) | AAAA | AAAI | IAAA |
|---|---|---|---|---|---|---|
| r < 1 | 43 | 36 = 84 % (77-89) | 545 ± 118 / 2440 ± 529 | 79 ± 6 %; 3.8 (3.7); 37 ± 8 / 88 ± 19 | 79 ± 6 %; 3.1 (3.1); 39 ± 8 / 91 ± 20 | 77 ± 6 %; 2.5 (2.4); 67 ± 15 / 122 ± 26 |
| 1-3 | 89 | 80 = 90 % (86-93) | 424 ± 62 / 2028 ± 295 | 89 ± 3 %; 4.0 (4.0); 26 ± 4 / 69 ± 10 | 88 ± 3 %; 3.3 (3.2); 26 ± 4 / 69 ± 10 | 89 ± 3 %; 2.7 (2.7); 75 ± 11 / 145 ± 21 |
| 3-10 | 285 | 246 = 86 % (84-88) | 502 ± 42 / 1926 ± 160 | 79 ± 2 %; 2.5 (2.3); 80 ± 7 / 145 ± 12 | 74 ± 3 %; 1.9 (1.6); 117 ± 10 / 233 ± 19 | 78 ± 2 %; 2.1 (2.0); 78 ± 6 / 176 ± 15 |
| 10-30 | 489 | 399 = 82 % (80-83) | 537 ± 35 / 2456 ± 160 | 24 ± 2 %; 1.3 (0.3); 928 ± 61 / 3443 ± 226 | 6 ± 1 %; 1.2 (0.1); 1107 ± 73 / 3638 ± 239 | 22 ± 2 %; 0.9 (0.3); 997 ± 70 / 3623 ± 254 |
| > 30 | 564 | 95 = 17 % (15-18) | 952 ± 127 / 10898 ± 1454 | 0 %; 1.1 (0.0); 1630 ± 225 / 12841 ± 1770 | 0 %; 1.0 (0.0); 1549 ± 215 / 10322 ± 1430 | 0 %; 0.9 (0.0); 1754 ± 252 / 7188 ± 1032 |
| all | 1,470 | 856 = 58 % (57-60) | 539 ± 24 / 2403 ± 107 | 31 ± 1 %; 2.0 (1.3); 576 ± 26 / 2117 ± 95 | 24 ± 1 %; 1.6 (0.9); 678 ± 30 / 2404 ± 108 | 30 ± 1 %; 1.5 (1.1); 447 ± 21 / 1763 ± 82 |

![Fraction of K0S pions with an L1 track](k0s_pion_track_fraction.png)

What the tables say (measurements, no design conclusion):

- A pion from a K0S decaying inside 3 cm behaves like a prompt particle: 80-90 % get a track, nearly all of those
  get about 4 own SmartPixels hits (AAAA), and the refit takes d0 from about 450 um to 25-40 um.
- Between 3 and 10 cm the refit still helps (80 um with 2.5 hits). Between 10 and 30 cm the prompt chain loses half
  the pions (47 %) while the extended chain keeps 82 %; only 16-24 % have an own SmartPixels hit, which is geometry
  (barrel layers end at 14.5 cm).
- **Between 10 and 30 cm and beyond, the refit attaches hits that are not the pion's** (1.3 accepted hits per
  track, 0.3-0.4 of them own; beyond 30 cm about 1.1 accepted, none own) **and the refit d0 / z0 are no better or
  worse than the outer-tracker track's** (extended chain, 10-30 cm: 928 against 537 um in d0). A model of the L1
  response has to reproduce this, and it is where the per-detector-scenario dependence is not the simple "more
  layers, better resolution" of prompt tracks.
- Too small to mean anything: the r < 1 cm line (43 pions), every "> 30 cm" width on the prompt chain (26 tracks),
  and any difference between AAAA and IAAA inside one radius bin of the hard-interaction table.

**Pions of in-time pileup K0S** (same selection) give the same picture with 3 times the numbers: 4,166 pions;
with a track 51 % (prompt) / 68 % (extended); with >= 1 own hit in AAAA 37 % / 43 %. Per radius: `out/tables.md`.
They are softer (pion pT 2.5 GeV in the median, 14 of 4,166 above 10 GeV).

**K0S with both pions above threshold (408, hard interaction): both reconstructed**

| chain | both pions have a track | ... each with >= 1 own SmartPixels hit: AAAA | AAAI | IAAA |
|---|---|---|---|---|
| prompt | 100 = 25 % (22-27) | 63 = 15 % (14-17) | 51 = 12 % (11-14) | 59 = 14 % (13-16) |
| extended | 176 = 43 % (41-46) | 83 = 20 % (18-22) | 61 = 15 % (13-17) | 77 = 19 % (17-21) |

**Slim tier (8,500 events): K0S with both pions reconstructed** — numerators only, no efficiency. Prompt chain:
923 hard-interaction + 728 pileup K0S (3,302 pion tracks); extended chain: 1,607 + 1,279 (5,772 pion tracks).
Per pion track, extended chain:

| decay radius (cm) | pion tracks | track d0 / z0 (um) | AAAA | AAAI | IAAA |
|---|---|---|---|---|---|
| r < 1 | 266 | 513 ± 41 / 1772 ± 141 | 97 ± 1 %; 3.8 (3.7); 26 ± 2 / 61 ± 5 | 95 ± 1 %; 3.2 (3.1); 26 ± 2 / 63 ± 5 | 97 ± 1 %; 2.5 (2.5); 65 ± 5 / 123 ± 10 |
| 1-3 | 446 | 511 ± 31 / 2139 ± 132 | 94 ± 1 %; 3.9 (3.7); 37 ± 2 / 84 ± 5 | 93 ± 1 %; 3.2 (3.1); 35 ± 2 / 82 ± 5 | 94 ± 1 %; 2.6 (2.5); 78 ± 5 / 162 ± 10 |
| 3-10 | 1,578 | 568 ± 19 / 2025 ± 66 | 90 ± 1 %; 2.5 (2.3); 87 ± 3 / 188 ± 6 | 83 ± 1 %; 1.9 (1.6); 125 ± 4 / 303 ± 10 | 88 ± 1 %; 2.2 (2.0); 86 ± 3 / 208 ± 7 |
| 10-30 | 2,840 | 584 ± 14 / 2397 ± 58 | 24 ± 1 %; 1.3 (0.3); 1047 ± 26 / 3510 ± 86 | 7 ± 0 %; 1.2 (0.1); 1199 ± 30 / 3902 ± 97 | 23 ± 1 %; 0.9 (0.3); 1076 ± 28 / 3772 ± 100 |
| > 30 | 642 | 1037 ± 53 / 5708 ± 293 | 0 %; 1.1 (0.0); 1606 ± 84 / 8393 ± 439 | 0 %; 1.0 (0.0); 1610 ± 85 / 8228 ± 432 | 0 %; 0.9 (0.0); 1736 ± 95 / 7740 ± 424 |

It confirms the study-tier pattern with small uncertainties (prompt chain: `out/tables.md`).

## 6. Track level: muons of J/psi, and generic charged particles

**Muons of J/psi -> mu mu, pT > 2 GeV, |eta| < 2.4 (slim tier, 8,500 events): 25 muons.** All 25 have a track in
both chains (25/25, 68 % interval 96-100 %); the extended chain holds the bit-identical track for each. All 12
J/psi with both muons in acceptance have both tracked.

| detector scenario | >= 1 own SmartPixels hit | mean accepted hits (own) | d0 / z0 half-width (um) |
|---|---|---|---|
| IIII (outer-tracker track) | — | — | 156 ± 41 / 1040 ± 270 |
| AAAA | 25/25 | 3.8 (3.8) | 16 ± 4 / 33 ± 8 |
| AAAI | 25/25 | 3.4 (3.4) | 16 ± 4 / 31 ± 8 |
| IAAA | 25/25 | 2.6 (2.6) | 35 ± 9 / 47 ± 12 |

25 tracks give a width to about 25 %: enough to say "like prompt muons", not enough to measure anything specific
to J/psi muons. In the study tier there are 4 such muons (3 in acceptance, all three tracked with 3-5 own hits):
too few to mean anything.

**All in-time charged particles with pT > 2 GeV, |eta| < 2.4 (study tier, AAAA, 1,000 events)**: 238,027 = 238 per
event, 45 per event from the hard interaction. By production radius (in brackets: from the hard interaction):

| species | production radius (cm) | particles | prompt track | extended track | extended refit with accepted SmartPixels hits |
|---|---|---|---|---|---|
| pion | r < 1 | 116,567 (17,681) | 83 % | 85 % | 85 % |
| pion | 1-3 | 1,859 (1,111) | 78 % | 82 % | 82 % |
| pion | 3-10 | 2,181 (541) | 66 % | 78 % | 78 % |
| pion | 10-30 | 4,031 (1,137) | 34 % | 65 % | 64 % |
| pion | 30-60 | 2,316 (783) | 5 % | 20 % | 19 % |
| kaon | r < 1 | 35,348 (4,399) | 83 % | 84 % | 84 % |
| proton | r < 1 | 22,791 (1,874) | 78 % | 80 % | 80 % |
| electron | r < 1 | 936 (584) | 63 % | 68 % | 67 % |
| muon | r < 1 | 799 (516) | 97 % | 98 % | 98 % |
| muon | 1-3 | 93 (82) | 92 % | 95 % | 95 % |
| muon | 3-10 | 44 (9) | 84 % | 93 % | 93 % |
| muon | 10-30 | 112 (21) | 75 % | 88 % | 87 % |

(Full table with the displaced kaons, protons and electrons: `out/tables.md`. The displaced pions here include the
K0S pions of section 5 — 5,636 of them — next to Lambda and nuclear-interaction products.)

## 7. Reading: is the sample enough for a gen-particle -> L1-track model?

- **Generic prompt charged particles: yes.** 117,000 prompt pions, 35,000 kaons, 23,000 protons with
  denominators per detector scenario in the study tier, and the slim tier adds 8.5 times as many tracks with their
  truth particle (without denominators, so for the track-parameter response, not the efficiency).
- **Pions from K0S specifically: enough to train a first response model and to validate it in coarse radius bins
  inside about 30 cm; not enough for fine bins or for the efficiency of pairs.** With denominators: 5,636 pions
  (1,470 hard + 4,166 pileup) per detector scenario, of which 3,686 have an extended track and about 2,240 an
  extended track with own SmartPixels hits in AAAA (hard + pileup: 706 inside 3 cm, 1,130 at 3-10 cm, 401 at
  10-30 cm). Without denominators the slim tier adds 5,772 tracked pions (extended) per detector scenario.
- **Thin populations:**
  - K0S decaying inside 1 cm with pions above threshold: 43 (hard) + 247 (pileup) pions.
  - pions at 10-30 cm with a genuine SmartPixels hit: 116 (hard, extended, AAAA); in AAAI 29.
  - beyond 30 cm: 564 pions but only 95 extended tracks and no SmartPixels hit by geometry — yet 47 % of the
    reconstructable K0S decay there.
  - complete K0S (both pions tracked, each with an own SmartPixels hit): 83 of 408 in AAAA, extended chain. A
    model of the correlated pair (shared vertex) has about 180 fully tracked examples in the study tier and about
    2,900 in the slim tier (no denominators).
  - high pT: 130 K0S pions above 10 GeV. K0S from a B_s of 20-90 GeV will often be harder than what is populated.
- **Muons from J/psi specifically: no.** 25 muons in 8,500 events, 3 in the study tier. What exists is generic
  muons: 799 prompt and about 250 displaced ones (inside 30 cm) in the study tier, 97 % tracked. A muon from a
  J/psi from a B is displaced by the B flight only (millimetres), which the generic prompt/b-decay muon population
  covers — that is an argument, not something this sample can test with 25 muons.
- **The signal itself is absent**: zero exclusive B -> J/psi K0S decays, as expected from the branching fractions.
  The kinematic correlations of the signal (J/psi and K0S from one vertex, their opening angle, the B pT) cannot
  be validated on these files; only the per-particle response can be learned here and applied to newly generated
  decays, which is the synergy asked for.
- Detector-scenario dependence is well populated for prompt particles; for displaced pions it is carried by a few
  hundred tracks per radius bin per scenario. Nothing in these files varies the quantization scenario at the
  particle level; that dependence would come from the per-track scans of the bits study (see the other avenue).

## 8. Choices made here that could have been made otherwise

- Truth counts of J/psi and B mesons are quoted from the slim tier (8,500 events) and K0S counts from the study
  tier (1,000 events), because the slim tier cannot count K0S. The two tiers are different event sets.
- K0S = pion pair with identical vertex and mass within 1 MeV. Not counted: K0S whose pion below |p| = 1 GeV left
  no hit, K0S -> pi0 pi0, K0S interacting before decaying. K0S -> pi+ pi- gamma falls outside the mass window.
- "With a track" uses the standard loosely-genuine association of the outer-tracker track (at most one foreign
  stub); when several tracks match one particle the highest-pT one is used. The SmartPixels track's own
  majority-match was not used to define the match, only to count own hits.
- Acceptance is pT > 2 GeV and |eta| < 2.4 on the true particle; the stored tracks start at 1.95 GeV.
- "From the hard interaction" follows the simulation's interaction label; in the slim tier it is the track's
  `tpFromHardInteraction`.
- The b -> J/psi K0S X chains were identified geometrically (K0S line of flight through the b-decay vertex within
  1 um), because the ancestry of GEANT-made pions is not stored. X includes any strong resonance (for example a K*).
- Resolutions are 68 % half-widths with no tail treatment; the prompt chain's d0 for pions made beyond 10 cm is
  dominated by tails.
- Only AAAA was used for the generic-particle table (the particles are the same in every scenario; track
  fractions on the outer tracker are identical).
- H -> tau tau files (350 events per detector scenario) were inventoried but not counted.
- Not done, because it is not light: nothing. The whole study ran in a few minutes, one process, below 1 GB.
