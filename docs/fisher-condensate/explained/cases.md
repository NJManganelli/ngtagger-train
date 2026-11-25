# fisherCondensate: the three cases fisherTracks, fisherJets, fisherEvents

2026-11-21, CST. Desk study after the physicist's direction of 2026-11-21 (evening): not ready for CMSSW. The earlier
CMSSW plan (README section 5.3) is withdrawn: its "second protected vertex finder" and the injection into the
tracklet-track consumers are dropped, because the vertex cycle shows the design was not realistic.

Names: the three cases are the physicist's: fisherTracks, fisherJets, fisherEvents. Networks are described by what they
are fed and their size. Old labels, once: "case 1 / 2 / 3" = fisherTracks / fisherJets / fisherEvents; the old network
labels are mapped in `networks.md`.

## The answer first

| | fisherTracks | fisherJets | fisherEvents |
|---|---|---|---|
| inputs | OT tracks + GTT primary vertex (+ the SmartPixels clusters, held in the SmartPixels system) | OT tracks + GTT primary vertex + SC4 jets (`L1puppiJetSC4`) and SC8 jets (`L1puppiJetSC8`) (+ clusters near those jets) | OT tracks + GTT primary vertex + L1 PF / PUPPI candidates (+ all clusters) |
| outputs | modified tracks: d0, z0, their uncertainties, origin probabilities | jets with updated tag information | general-purpose event-level information (e.g. many b jets, SUEP-like) |
| runs in | the SmartPixels system, one or several new FPGAs per track-finding processor, fed that processor's tracks | the SmartPixels system; the jet-level step needs the jets from Correlator Layer 2 | a system that sees all clusters and tracks; none exists (the physicist's assessment, below) |
| destination | Correlator Layer 2, at jet tagging (Layer 1 cannot wait) | the Global Trigger, partly in parallel with Layer 2 | the Global Trigger |
| what it needs to look at (measured, TTbar) | the tracks inside a z0 window: 33 % of OT tracks (`fishertracks_window.md`) | tracks within ΔR 0.4 of an SC4 or 0.8 of an SC8 jet: 57 % of OT tracks and 37 % of clusters; 26 % of tracks if the z0 window is applied as well | everything: 187 OT tracks and 73k clusters per event |
| closest existing result | the jet trainings "IIII candidates + per-track outputs" are exactly this configuration (numbers below) | the per-track part carries over; the jet step was studied only in the form "PUPPI constituents + per-track outputs" | the census only |

In all three cases today's track-finding processors send finished tracks to the SmartPixels system, which holds the
clusters; the track-finding processors never see clusters.

**A separate architecture, not one of these cases.** The only design in which one processor sees stubs and clusters
together is the jointFit variant: a new SmartPixels joint track-finding processor that replaces today's track-finding
processors. It is not costed or folded into these cases.

**The vertex flaw, and its repair.**
- **The flaw:** the networks of the first round read the GTT primary vertex from the AAAA files. That vertex is built
  from seedlessRefit tracks, while all three cases use the vertex built from OT tracks. The two differ in 99 % of
  events (measured).
- **The repair:** fisherTracks is retrained with the OT-only vertex, inside the z0 window, and the old and new numbers
  are compared side by side in `fishertracks_window.md`, section 4.

---

## fisherTracks: OT tracks + GTT primary vertex → modified tracks, into Correlator Layer 2

**Inputs and outputs.**
- **In:** a track-finding processor's tracks (helix parameters, covariance, quality words), the GTT primary vertex z,
  and the SmartPixels clusters inside each track's windows, looked up inside the SmartPixels system.
- **Out, per track:** the d0 and z0 corrections, their uncertainties (or a compressed quality word), and five
  probabilities (b/c-hadron daughter, produced beyond 0.1 cm, beyond 2.75 cm, hard interaction, genuine).

**Only tracks near the primary vertex.**
- **Why:** tracks from pileup vertices are rejected downstream anyway (the physicist), so fisherTracks evaluates only
  tracks inside a z0 window around the GTT primary vertex.
- **The window:** twice the GTT association cuts (0.74-3.20 cm by |η|).
  - TTbar: keeps 33 % of the OT tracks; loses 2.9 % of hard-interaction tracks in events whose vertex is right.
  - Per processor per event: 6.8 tracks on average, 27 at the 99.9 % point (measured; `fishertracks_window.md`).

**Where it runs and what it feeds.**
- **Placement:** in the SmartPixels system, per track-finding processor. The links still deliver up to 2 × 104 tracks
  every 450 ns; the network behind the window sees about 7 per event.
- **Destination:** Correlator Layer 2, not Layer 1.
- **No cycle:** it does not replace any input of the GTT or of Layer 1. Both keep the OT tracks; the GTT primary vertex
  is built from OT tracks, and the modified tracks do not feed back into it.

**The microsecond before the vertex (a note, not a design).**
- **The fact:** in the real system the tracks arrive up to 1 µs before the GTT primary vertex (the physicist).
- **Work that needs no vertex:**
  - receiving and buffering the tracks;
  - the helix extrapolation to the 8 SmartPixels surfaces;
  - the window search;
  - fetching the candidate clusters and their fixed-slot ordering by distance;
  - any per-cluster processing that does not use the vertex.
- **Work that needs it:** the z0 window decision itself, and every input built from the vertex: z0 − z_vertex, the
  vertex z, and the clusters' pointing to the vertex in z.
- **The networks as trained:** they feed the track embedding, which contains z0 − z_vertex, into every cluster token.
  As built, their per-cluster part therefore waits for the vertex.
- **What would change that:** a form whose per-cluster part sees only the track and the cluster, with the vertex
  entering after the pooling, could do most of its arithmetic in that microsecond.
- **Its limit:** that per-cluster work would then run on every track, not only on the windowed ones. Either it is
  cheap enough to run at link capacity, or the window is applied first and the microsecond is used only for the window
  search.

**What that configuration means for jets.**
- **Built from OT tracks:** PUPPI candidates (Layer 1) and the SC4 jets (Layer 2).
- **What arrives late:** the updated d0 / z0 / probabilities arrive at the tagging stage, attached to the charged
  constituents through their track.
- **This is exactly the configuration of the jet trainings with IIII candidates plus per-track outputs** (README
  sections 3.2 and 5.1). First-round numbers (vertex from the AAAA files, all tracks; b efficiency at 10 % light-quark
  fake rate, study tier, out of fold):

  | per-track outputs attached to IIII candidates | b efficiency |
  |---|---|
  | none (IIII candidates alone) | 0.352 ± 0.017 |
  | network fed OT track + vertex only | 0.403 ± 0.021 |
  | network fed OT track + vertex + clusters, 1.1M | 0.813 ± 0.013 |
  | networks fed OT track + vertex + clusters, 116k / 56k / 25k | 0.748 / 0.777 / 0.699 |
  | network fed the seedlessRefit outputs, arriving late in the same way | 0.781 ± 0.012 |
  | today's seedlessRefit variant (PUPPI and jets built from seedlessRefit tracks, plus the network fed the refit's outputs) | 0.801 ± 0.013 |

  The retrained numbers (OT-only vertex, z0 window; tracks outside the window carry OT values and a flag) are in
  `fishertracks_window.md`, section 4.

**What carries over.** The per-track networks (`networks.md`), the window-cluster table specification (README 5.2), the
jet configuration above.

**Labels and training data.**
- **Per-track labels:** the matched particle's d0 / z0, b/c ancestry, production radius, hard-interaction flag, and the
  own-cluster flag. All are truth.
- **Data available:** the study tier (1,150 events) suffices for the per-track networks.
- **Data for the tagger at scale:** the window-cluster table on about 9,000 TTbar events.

**Not known.**
- **Layer 2's deadline:** how much of the microsecond, plus the network's latency, Layer 2's input deadline allows.
- **Joining at Layer 2:** how the per-track words meet the PUPPI candidates there; a track key must travel with the
  candidates.
- **The tagger:** whether Layer 2's NG tagger can take the extra per-constituent inputs.
- **Hardware size:** `hardware.md` and `fishertracks_window.md`, section 3.

---

## fisherJets: OT tracks + GTT primary vertex + SC4 / SC8 jets → jets, straight to the Global Trigger

**Which jets (the physicist).**
- **The jets:** the seeded-cone 0.4 PUPPI jets, `L1puppiJetSC4` (the jets the NG tagger runs on), and the seeded-cone
  0.8 jets, `L1puppiJetSC8`, an alternative clustering that often overlaps the SC4 jets.
- **Excluded:** track jets.
- **Already used:** the existing jet study uses `L1puppiJetSC4`.
- **What matters:** only tracks and clusters near these jets.

**Size estimate (measured).** Study tier, IIII files (jets and vertex built from OT tracks, as today), TTbar, 800
events (H→ττ in brackets). The jet selection is my choice: SC4 and SC8 jets with pT > 15 GeV and |η| < 2.4 (the
tagger's acceptance). "Near" means within ΔR 0.4 of an SC4 axis or 0.8 of an SC8 axis; a cluster's η is taken from its
position relative to the vertex.

| per event | mean | median | 16-84 % of events | 99 % | max |
|---|---|---|---|---|---|
| SC4 / SC8 jets | 8.9 / 8.6 (6.9 / 7.5) | 9 / 8.5 | 6-11 / 6-11 | 14 / 14 | 15 / 16 |
| share of OT tracks near an SC4 jet | 27.7 % (19.9 %) | 27.5 % | 20.7-35.1 % | 45.8 % | 52.2 % |
| near an SC8 jet | 56.8 % (48.4 %) | 57.4 % | 44.7-69.5 % | 81.3 % | 87.4 % |
| near either | 57.1 % (48.6 %) | 57.8 % | 45.0-69.9 % | 82.0 % | 87.4 % |
| near either and inside the z0 window (twice the association cuts) | 25.5 % (19.6 %) | 25.1 % | 17.0-34.2 % | 46.3 % | 55.3 % |
| share of clusters near an SC4 jet | 10.2 % (8.7 %) | 10.1 % | 6.9-13.5 % | 18.3 % | 21.1 % |
| near an SC8 jet | 36.9 % (34.2 %) | 36.9 % | 25.4-48.7 % | 59.6 % | 65.8 % |
| near either | 37.1 % (34.5 %) | 37.0 % | 25.6-48.9 % | 59.7 % | 65.9 % |

Per track-finding processor (9 phi sectors of 40°, the first from −20°: an assumption), TTbar:

| per processor per event | mean | 99 % | 99.9 % | max |
|---|---|---|---|---|
| OT tracks | 20.8 | 41 | 53 | 59 |
| OT tracks near a jet | 12.0 | 33 | 43 | 52 |
| OT tracks near a jet and inside the z0 window | 5.3 | 19 | 25 | 41 |
| clusters | 8,151 | 10,404 | 11,055 | 12,090 |
| clusters near a jet | 3,044 | 6,980 | 7,998 | 8,770 |

Reading:
- **SC8 dominates the region.** It covers twice the tracks and almost four times the clusters of SC4. If SC4 alone
  sufficed, the region would hold 28 % of the tracks and 10 % of the clusters.
- **With the z0 window, the jet region adds little** to the window alone (25.5 % against 32.6 % of tracks): most tracks
  in the window are near a jet anyway.

**Hardware, following directly from fisherTracks' numbers (estimated).**
- **Per-track part:** if fisherJets runs the same per-track networks on the tracks near a jet and inside the window
  (25 at the 99.9 % point per processor), the arithmetic is that of fisherTracks with N about 25-32. It is the
  `fishertracks_window.md` table: the 25k network at 0.77-1.02 of one VP1802-class device.
- **Without the window,** the tracks near a jet need N ≈ 43-52: about 1.4-1.7 times those numbers.
- **The jet-level step is not estimated:** it is about 14 jets per event per detector at most, small next to the
  per-track arithmetic.

**"Partially in parallel with Layer 2": my reading, for the physicist to confirm.**
1. **Before the jets exist:** the per-track part runs as soon as the tracks and the GTT primary vertex are there. That
   is the window search, the per-track network, and the per-track outputs in a per-event buffer indexed by track. The
   vertex-free part could even run in the microsecond before the vertex (as in fisherTracks).
2. **After Layer 2's SC4 and SC8 clustering:** the jet axes (and, if sent, the constituents) arrive from Layer 2. The
   jet step then associates the buffered track outputs with each jet (ΔR to the axis, or the constituent list) and runs
   a jet-level tagger.
3. **The join:** the result goes to the Global Trigger, where it joins the jets Layer 2 sends there (by jet index or
   position). Only the jet step lies on the critical path after Layer 2.

**What carries over.**
- **The per-track part:** fully.
- **The jet step, only loosely:** this study's tagger read the PUPPI constituents plus per-track outputs. A tagger that
  gets only the jet axis would read tracks associated by ΔR, without the candidates' calorimeter information; that
  input set was not studied.
- **The census of jet cones** (775 clusters per SC4 jet, 52 from the hard interaction, 22 from b/c decays in b jets)
  applies.

**Labels and training data.** As fisherTracks, plus jet flavour from generator-jet matching. No training for fisherJets
was done in this round.

**Not known.**
- **The handover:** what Layer 2 hands the SmartPixels system (axes only, or constituents) and when.
- **The Global Trigger interface:** its format and bandwidth for an extra per-jet word.
- **Latency:** whether the jet step fits between Layer 2's output and the Global Trigger's deadline.

---

## fisherEvents: OT tracks + GTT primary vertex + L1 PF → general-purpose event-level information

**The physicist's assessment, recorded as given.**
- "Out of luck": fisherEvents needs to look at everything, and in hardware it might be impossible. It would need a
  system aggregating all clusters and all tracks.
- No system today sees the global level like that, except the GTT, which is more limited in its inputs.
- Nothing is designed around it here.

**What it would take, in numbers (measured).** All 73.4k SmartPixels clusters per event (about 8,150 per phi sector)
and all 187 OT tracks, plus the PF / PUPPI candidates. Examples of outputs:
- a count of heavy-flavour-like tracks: high b-jet multiplicity, indirectly;
- a soft-particle density from clusters: SUEP-like signatures, where perhaps only the clusters matter. 1,091 particles
  per event with pT ≥ 1 GeV leave clusters on at least 3 surfaces, against about 230 above 2 GeV where the OT finds
  tracks.

**What carries over.**
- **The census:** cluster multiplicities, particles below the OT threshold.
- **The design-space targets 6-7 of the README:** object condensation over clusters overlaps the paused pair-finder /
  seeding work, which stays paused.

**Labels and training data.** None exist. It would need signal samples (e.g. HH → 4b, SUEP) and minimum bias at 200
pileup with the cluster table, for rates. No training was done.
