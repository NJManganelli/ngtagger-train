# Displaced track-pair finder using the absence of SmartPixels hits — design sketch

2026-11-14 (written about 09:50 CST, the machine's clock). A sketch for discussion; nothing here has been run.
Companions: `COUNTS.md` (K0S and J/psi counts), `INVENTORY.md` (tables and truth links), `FEASIBILITY_flow.md`.

Words: *detector scenario* = IIII, AAAA, AAAI, IAAA. *Outer-tracker track* = the L1 track before the SmartPixels
refit (`L1TTrack` on the prompt collection, `L1TExtTrack` on the extended collection). SmartPixels angles in the
present files are placeholders: nothing here is a statement about angle quality or detector design.

## 1. The idea, and why it is reasonable

A K0S (or Lambda, or any neutral particle decaying to two charged ones) that decays at radius R leaves:

- two opposite-charge outer-tracker tracks whose helices meet at one point at radius R;
- SmartPixels clusters on the layers **outside** R, on both tracks;
- **no** cluster of its own on the layers **inside** R, on either track.

SmartPixels barrel layers sit at r = 2.85, 5.95, 10.3 and 14.5 cm. In TTbar, K0S with both pions above 2 GeV have a
median decay radius of 27.5 cm, and 47 % decay beyond 30 cm. Of the 176 (in 1,000 events) with both pions tracked
on the extended collection, 83 (AAAA) have their own SmartPixels hits on both pions; the other half are the
population this finder is for.

Two things already seen in this study make the idea more than plausible:

- The present refit, asked to attach hits to a pion made beyond 10 cm, attaches mostly other particles' clusters
  (`FEASIBILITY_flow.md`). The refit has no notion of "there should be nothing here". A finder that says so also
  tells downstream users not to trust the refitted d0 and z0 of those tracks.
- K0S and Lambda tracks have large d0 and sit in light jets. Offline b tagging removes them for that reason.

## 2. Design

### Step 1 — pair candidates (plain geometry, no learning)

Input: outer-tracker tracks with the five-parameter fit (d0 free; a fit that forces d0 = 0 gives the wrong helix
for these tracks).

- Opposite charge, both pT > 2 GeV, opening within about 1 in eta-phi, z at the crossing point agreeing.
- Intersect the two circles in the transverse plane: zero, one or two crossing points. Keep the crossing where
  the two tracks agree in z and the pair momentum points back from the crossing to the beam line.
- Per pair: vertex radius R and z, distance of closest approach of the two helices, pointing angle, pair pT,
  mass under pi pi (K0S), p pi (Lambda) and e e (photon conversion) hypotheses.

To be measured first: the pair efficiency for true K0S and the number of random pairs per event at 200 pileup.

### Step 2 — SmartPixels evidence on each track of the pair

Project each outer-tracker helix inward through every SmartPixels barrel layer and disc of the detector scenario.
At each crossing open a window sized by the projection uncertainty and collect, per layer:

- number of clusters in the window;
- best cluster's residuals in the two local directions, in units of the projection uncertainty;
- best cluster's angle agreement: measured alpha and beta against the incidence angles the helix predicts;
- whether the layer is inside or outside R, and by how much;
- whether the crossing is on active sensor at all (a missing hit at a gap is not evidence).

The angle agreement is where SmartPixels differs from a plain pixel detector: at 200 pileup a random cluster will
often be in the window on the inner layers, but it will rarely have the incidence angles of this track. This is
also where the quantization scenarios enter: bits for x and y set the residual resolution, bits for alpha and beta
set the angle agreement.

### Step 3 — the decision

Three levels, each a baseline for the next:

1. **Cuts:** no compatible cluster inside R on either track, compatible clusters on the layers outside R.
2. **Small network on a fixed-size input:** 2 tracks x (4 barrel layers + discs) x about 8 numbers, plus the pair
   quantities of step 1. This is my recommendation as the main model. The input has a fixed shape, so a graph
   network buys nothing here and a small dense network is much easier to put in firmware.
3. **Set or graph network over all clusters in the windows:** only if level 2 is limited by having kept one
   best cluster per layer.

Outputs: probability that the pair is a real two-track decay; which species (K0S, Lambda, conversion, nuclear
interaction, random pair); the innermost layer the decay lies beyond.

When R lies between layers (decay beyond layer 2 or 3, the case named in the request), the outer layers give
positive hits, and a refit using only those layers gives a far better vertex than the outer tracker alone. When R
is beyond 14.5 cm there is only absence, which is weaker evidence: a fake track or an inefficiency looks the same.

### Labels

Truth pairs as in `COUNTS.md`: a pi+ and pi- tracking particle with identical production vertex and the K0S mass
(likewise Lambda and conversions). Random opposite-charge pairs passing step 1 are the background.

## 3. In the tagger training

Two uses, the first cheap.

**Extra per-candidate inputs.** For every jet constituent that is a member of an accepted pair, add: pair score,
species probabilities, vertex radius, pair mass, innermost layer the decay lies beyond. Constituents in no pair get
zeros and a flag. The hook exists: `load_jets(track_override=...)` in `src/ngtagger/data/nano.py` already replaces
per-track columns from an external table. It becomes a fourth set of tagger inputs, "+ displaced-pair
quantities", trained per detector scenario with the same trial policy and read at the 10 % light-jet fake rate.

What it should buy: the tagger can tell a large-d0 track from a K0S or Lambda from one from a b hadron, which
should lower the light-jet fake rate; and K0S in a jet is a handle on strange jets if that class is wanted.

**A pair list as a second input set** (up to about four pairs per jet). Heavier change to the model; only if the
per-candidate version shows a gain.

For the B -> J/psi K0S study the finder is used directly: dimuon plus K0S candidate, no tagger involved.

## 4. Limits and risks

1. **Collection.** On the prompt collection both pions are tracked for 100 of 408 K0S; on the extended collection
   176. Track finding seeded from the beam line loses displaced tracks, so the finder is mostly an
   extended-collection, beyond-baseline item. It can be run on both.
2. **Decays beyond about 35-50 cm** cannot give four stubs, so they are lost whatever is done here.
3. **Labels exist only in the 1,000 study-tier events** (tracking particles and the full cluster table are dropped
   in the slim tier): about 176 true tracked pairs on the extended collection, about 90 of them without own hits.
   Enough for steps 1-2 and the cuts; too few to train and test a network. The 350 H -> tau tau study-tier events
   add a little. More needs a production keeping a reduced tracking-particle table and the cluster table.
4. **Random clusters at 200 pileup** on the inner layers, and the size of the projection window from an
   outer-tracker-only track. Neither is measured yet.
5. **Pairing in firmware** is combinatorial; the windows of step 1 have to keep it bounded.
6. **Placeholder angles.** The size of the angle-agreement gain cannot be concluded from the present files.

## 5. Proposed first step (no new production)

On the 1,000 study-tier TTbar events, both collections, the three SmartPixels detector scenarios:

- step 1 efficiency for true K0S and random pairs per event;
- step 2 quantities for true pairs and random pairs, split by vertex radius;
- the cuts of level 1 as a first efficiency-against-fake-pairs curve.

About one day of agent work, minutes of CPU.
