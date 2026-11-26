# The ranking plus broken-line chain across the two FPGAs of the track-finding processor

## Plan (written Thu Nov 26 00:22 CST 2026 by `date`, before any number of this layout study)

**The question (the physicist, verbatim):** "Please also have another agent review how this would be implemented
across 2 separate FPGAs. The hybrid splits the early and late stages, while things could instead run in ~2 eta
sectors with some stub overlaps between the two".

**The chain** is the one of `PLAN.md` / `RESULTS.md` beside this file: the hybrid's prompt seeding kept (input
router, VM router, TrackletProcessor), then projection of each seed to every crossed surface, ranking forests per
surface and slot, the broken-line fit from coefficient tables with skips by subtraction, and duplicate removal. A
track-quality network may follow (stand-in: the six-output network of
`doc-archive/track-mvas-unattached-clusters/SHARED_NETWORK.md`). Displaced (triplet) seeding is an option.

**The two layouts.**
- **(A) split by stage:** FPGA 1 runs the early stages, FPGA 2 the late ones, as the hybrid does.
- **(B) split by η:** each FPGA runs the whole chain for one η half. Stubs near the boundary are delivered to both.

**Terms.**
- **FPGA+ / FPGA−:** the two VU13Ps in layout (B), for the +z and −z halves.
- **Native side of a stub:** the side (+z or −z) of the DTC that sends it, decoded from the TFP channel number of
  `L1TOTStubDTC` (TTDTC.cc: channel % 24 = side × 12 + slot; channel / 24 = which of the two overlapping φ regions).
- **Ownership rule:** the rule that gives each seed to one FPGA. Only the owner keeps the seed.
- **Needed stubs of a seed:** its two seed stubs, plus every stub its projection windows can reach on each crossed
  surface (window z-extent on the barrel; the disc on the seed's side).
- **Overlap width of a barrel layer:** how far, in stub z, an FPGA must receive stubs from the other side, so that
  every seed it owns finds all its needed stubs there.
- **Duplicated stubs:** stub copies that go to both FPGAs, as a fraction of all stub copies in the nonant.

**Inputs from the OT study, and which ones.**
- From `RESULTS.md`: the seeds (`out/seeds_ttbar_fNN.npz`), the phase-1 slots (46), the phase-2 tag-4 slots (74),
  the per-pipeline costs (section C3), the tag-4 chain at price 50 (τ 0.6, χ²/ndf < 50; the physicist's headline
  price).
- The tag-5 rerun (windows on position-genuine seeds) is under way. Its candidate files and slot file already exist
  (`out/cands5_*`, `out/slots_p2c.json`) but are not yet in `RESULTS.md`. I use the tag-5 windows for the overlap
  (they are the latest), and the tag-4 windows beside them. Costs are given for 46, 74 and the tag-5 slot total,
  labelled as provisional.
- Their code is imported read-only (`python -B`, no bytecode written there). My code and outputs are in
  `~/smartpixels/scratch_local/ot_tf_two_fpga/`.

**Files.** Measurements on validation and test TTbar 8, 9, 10 only (canon_v5, AAAA). TTbar 4, 6 and H→ττ 7, 8 are
never read. The barrel radius table of the crossings is built from 5 events of TTbar 8 (geometry only).

### What I measure

1. **Stub inventory per nonant-event.** Stub copies delivered by the DTCs, by native side, DTC slot and φ region. I
   check that the native side equals the sign of the stub's z. Mean, 99.9 % point and largest.
2. **Ownership rules, scanned.**
   - **Rule T(r_ref):** the sign of the seed helix's z at radius r_ref. r_ref = 25, 40, 55, 70, 90, 110 cm, and ∞.
     r_ref = ∞ is the sign of tan λ, which is today's TFP output-channel rule (`TrackFindingProcessor.cc`:
     channel = cot < 0).
   - **Rule I:** the native side of the seed's inner stub.
   - **Boundary offset b** (owner = FPGA+ when the z at r_ref is at least b), scanned from −10 to +10 cm for the load
     balance.
3. **Overlap widths per barrel layer**, for each rule:
   - **(a) as measured:** the largest reach of the needed stubs of owned seeds across z = 0 (100 % of the sample),
     and its 99.99 % point;
   - **(b) geometric bound:** the seeding cuts' z0 ranges (|z0| < 15 cm or 22.5 cm by seed type), with the largest
     window.
   - The needed stubs: the two seed stubs, and on each crossed barrel layer the window's z-extent (crossing z ± the
     window's half-width in z), from the tag-5 window table and, beside it, tag 4. As a check, the candidate stubs
     actually found (`cands5`).
   - Discs: a seed never needs the other side's discs. This is checked, not assumed.
4. **Duplicated stub fraction**, for each rule and offset b, at the measured widths. Stub copies per FPGA per
   nonant-event (mean, 99.9 %).
5. **Seeds per FPGA:**
   - owned seeds per nonant-event (mean, 99 %, 99.9 %, largest), and pipelines per FPGA;
   - for the pipeline count I scale the OT study's 780 at the 99.9 % point by the measured ratio (half's 99.9 % point
     over the whole nonant's, both on files 8-10);
   - seeds that both FPGAs would form, which the non-owner forms and then drops.
6. **Duplicates across the boundary.**
   - The tag-4 chain at price 50, rerun read-only to get every accepted track before duplicate removal.
   - Duplicate removal is then applied (i) jointly, as today, and (ii) per FPGA by the ownership rule.
   - The extra tracks of (ii) are the cross-FPGA duplicates per event, counted by the same track-to-particle rule as
     the OT study.
   - Output channel: the share of output tracks whose fitted tan λ sign differs from their owner's half, and their
     |η|.
7. **Displaced option:** the same overlap measurement for the triplet seeds (`out/dseeds_*`, |z0| < 27 cm, d0
   free), from their three stubs and their helix crossings with the largest prompt window as a stand-in. Marked as an
   estimate.

### What I look up or estimate (no new measurement)

- Where the hybrid splits: public sources first (firmware talks and proceedings), then the CMSSW wiring
  (`TrackletConfigBuilder.cc` memories and their word widths). What crosses, in words per clock: stub copies × the
  AllStubs word, seeds × the TrackletParameters word, from item 1 and the OT study's seed counts.
- The Apollo's FPGA-to-FPGA links: count, speed and medium, from published Apollo papers and talks.
- Latency: chip crossing (published link latency), serialization of a word, SLR crossings.
- Per-FPGA resources, as % of one VU13P (1,728,000 LUTs, 12,288 DSPs, 2,688 block RAM, 1,280 UltraRAM):
  - the OT study's per-pipeline costs (C3) at 46, 74 and 78 slots;
  - the seeding at the hybrid's published full-sector numbers (an upper bound, as in C3);
  - the duplicate removal;
  - the track-quality stand-in;
  - the displaced filter at the OT study's raw rate with a tenfold reduction assumed.
- DTC-to-TFP routing: which DTC slots carry overlap stubs, and the link or stub duplication each routing option
  needs (duplicate DTC links, or forward over the FPGA-to-FPGA links).

### Rules

- The ownership rule and offset for layout (B) are chosen by the smallest duplicated-stub fraction at a load balance
  within 2 % (mean owned seeds per FPGA). Ties go to the rule that matches the output-channel definition. This is
  declared now.
- **Recommendation criterion, declared now.** For the baseline configuration (74 slots, 50 × 3 forests, 360 MHz,
  high-cost LUT case), take the layout with the lower larger-FPGA LUT fraction, provided that:
  - the FPGA-to-FPGA traffic is under half of the published link capacity;
  - the added latency is under 0.3 µs.
  Otherwise, the other layout. The other configurations are reported beside it.
- Numbers are marked [M] measured, [E] estimated, [L] looked up (with citation).
- **Material** (back to the coordinator before going on): an ownership rule that loses owned seeds' stubs at the
  measured widths; a cost basis that contradicts the OT study's by more than 20 %.
- **Minor** (documented, work continues): anything else.

### Deviations

(Recorded below as they happen, each before the numbers it affects.)

1. **The native side is not the z sign in the PS barrel's flat part. A rule is added (minor; 00:33 CST, before
   any overlap number).** In the first inventory, the DTC side of a stub equals its z sign everywhere except the flat
   PS barrel:
   - L1 at |z| < 15 cm, L2 at |z| < 25 cm and L3 at |z| < 34 cm;
   - there, about half of the stubs at either z sign come from each side's DTCs (side-0 share 0.58, 0.53, 0.48 for
     L1, L2, L3, alike for z > 0 and z < 0);
   - these stubs sit on DTC slots 0, 2 and 4 of both sides, which also carry disc and tilted stubs.

   This is consistent with flat PS rods read out from one end, alternating from rod to rod. It is a reading of the
   data, not checked in the cabling map.

   So rule I as declared (the native side of the inner stub) gives L1L2 seeds near z = 0 to an FPGA at random with
   respect to z. I keep it, and add **rule Iz**: the sign of the inner stub's z. The overlap is defined in stub z, and
   the routing is counted per DTC link. The plan's inventory check (native side equals z sign) is therefore reported
   as failed for the flat PS barrel.
2. **Baseline configuration: 78 slots, not 74 (minor; written 00:45 CST, after the per-FPGA cost tables were
   computed).**
   - While this study ran, `RESULTS.md` adopted the tag-5 working point: 78 slots, 50 × 3, price 50, χ²/ndf < 30.
   - I state the recommendation criterion on 78 slots and show 74 slots beside it.
   - The ordering is the same for both: the larger FPGA's LUT share is 86 % against 99 % at 78 slots, and 83 %
     against 95 % at 74 slots, for (A) against (B).
3. **The cross-boundary duplicate count uses the tag-4 chain (minor; 00:45 CST).**
   - The tag-4 chain at price 50 (τ 0.6, χ²/ndf < 50) was the latest final configuration with seeds, candidates and
     scores on disk when item 6 started.
   - Its joint duplicate removal reproduces the OT study's kept-track counts exactly on files 8, 9 and 10 (20,717,
     20,884 and 21,150).
   - The overlap widths themselves use the tag-5 windows.
4. **Displaced seeds: the ported front end and its filter (minor; 00:38 CST, before any displaced overlap
   number).**
   - The plan named `out/dseeds_*`, the upper-side emulation. While this study ran, the OT study added the ported
     front end (`out/dseedsP_*`, the real rate) and its seed filter (threshold 0.024, `RESULTS.md` B3b).
   - Item 7 uses both the ported seeds and the seeds that pass the filter.
   - The window stand-in is the largest prompt tag-5 half-width in z per layer. No displaced window table exists yet.

---

## Results (written Thu Nov 26 00:46 CST 2026)

Marks: **[M]** measured on canon_v5 AAAA TTbar 8, 9, 10 (300 events, 2,700 nonant-events); **[E]** estimate on the
OT study's cost basis; **[L]** looked up (source given). "VU13P %" is of one VU13P (1,728,000 LUTs, 12,288 DSPs,
2,688 block RAM, 1,280 UltraRAM).

### Answer

**Update 01:04 CST:** at the new 62-slot baseline (D2 and D4 capped at 8), the recommendation is unchanged. (A) with 2 of the 5 pipelines on FPGA 1 is at 63 % / 71 %, against 84-93 % per FPGA for (B). See the update section at the end.

**Split by stage (A), with the replacement's pipelines shared between the two FPGAs.** The η split (B) works, but it
costs more on every count measured here:
- one extra pipeline (3 + 3 against 5);
- 16 % of the stub copies delivered twice;
- 32 of the 48 DTC links carrying stubs that the other FPGA needs;
- 1.2 more duplicate tracks per event, unless a cross-FPGA check is added.

**The η split would cost.**
- **Overlap [M].** With the best ownership rule (a seed belongs to the half of its z at r = 70 cm), the overlap must
  reach 34, 25, 14, 7, 19 and 23 cm across z = 0 in L1-L6. Then 16.3 % of all stub copies go to both FPGAs. The
  projection windows set most of this: the seed stubs alone need 5.5 %.
- **Routing [M].** The flat PS barrel rods (L1-L3 near z = 0) reach the TFP through both sides' DTCs, independent of
  the stub's z. So 32 of the 48 DTC-to-TFP links carry stubs the other FPGA needs: 6-62 % of each link's stubs. The
  DTCs would have to send duplicate links, or each FPGA forwards about 290 stub copies per nonant-event (99.9 % point)
  to the other one, through one more chip crossing.
- **Pipelines and duplicates [M].** Each half's 99.9 % seed point is 0.60 of the whole nonant's, so each FPGA needs
  3 pipelines at 360 MHz: 6 in all, against 5 for (A). Removing duplicates on each FPGA alone leaves +1.19 duplicate
  tracks per event (11.2 → 12.4); efficiency and fakes are unchanged.

**What (A) needs.**
- **Placement [E].** The late FPGA cannot hold the whole replacement at the working point: 5 pipelines, duplicate
  removal and track quality come to 2.35M LUTs, 136 % of one VU13P. Two of the 5 identical pipelines go beside the
  seeding on FPGA 1.
- **Fill [E].** Larger FPGA 86 % (FPGA 1 73 %, FPGA 2 86 %), against 99 % on each FPGA for (B).
- **Crossing [E, M].** 15-17 of the 54 FPGA-to-FPGA links, one crossing of about 150 ns, the same crossing the hybrid
  has.

**Neither layout fits the 70 % LUT guide** with the 50 × 3 forests in the high-cost LUT case (12 LUTs per split
node), the OT study's working point. With 20 × 3 forests, or the low-cost LUT mapping, (A) sits at 49-52 % per FPGA
and (B) at 63-75 %.

**Main uncertainty:** the seeding's real cost on FPGA 1. No published per-stage numbers exist. The stand-in, 0.40M
LUTs, is the whole tracklet sector from the VM router through matching, so it is an upper bound. It decides how
many pipelines fit beside the seeding, and how much (B) loses by duplicating the seeding.

### 1. Where the hybrid splits today [L]

**Source 1: PoS(LHCP2024)278** (M. Larson, "Level-1 Tracking at CMS for the HL-LHC"), §4, Figure 4, read from the
figure itself:
- **FPGA 1:** InputRouter → InputStubs → VMRouter → (AllStubs, VMStubs) → TrackletProcessor → TrackletParameters.
- **FPGA 2:** VMStubsMERouter (new) and ProjectionCalculator (new) → MatchProjections and MatchParameters →
  MatchProcessor → FullMatch → TrackBuilder → DuplicateRemoval → KalmanFilter → TrackQuality.
- Caption: "generation of tracklets to be done in FPGA1, and the projection and matching of stubs to these
  tracklets, as well as track fit and quality evaluation, in FPGA2."
- §5: the CMSSW emulation "has been updated to include the modifications for the dual-FPGA project".

**Source 2: the CMSSW wiring** (`L1Trigger/TrackFindingTracklet/src/TrackletConfigBuilder.cc`, read only). Exactly
two memories run from an FPGA-1 module to an FPGA-2 module:
- `AS_<layer>PHI<region>n1`, AllStubs, 42 bits: VMRouterCM → VMStubMERouter (`writeASMemories`);
- `TPAR_<seed><TP>`, TrackletParameters, 56 bits: TrackletProcessor → ProjectionCalculator (`writeTPARMemories`).

The bracketed numbers in the memory list are word widths: DTCLink [36], AllStubs [42], TrackletParameters [56],
TrackFit [126].

So the OT study's note is **confirmed**: seeding is on FPGA 1; the ProjectionCalculator, VMStubMERouter,
MatchProcessor and TrackBuilder are on FPGA 2. **DuplicateRemoval, KalmanFilter and TrackQuality are on FPGA 2 too.**
All 48 DTC input links land on FPGA 1, where the InputRouter is.

**What crosses, in words per clock** [M counts, word widths from the wiring]:

| crossing word | per nonant-event: mean / 99.9 % | words per clock at 360 MHz (162 clocks per 450 ns) | at 240 MHz (108) | links (64-bit payload per link per 360 MHz clock = 23 Gb/s) |
|---|---|---|---|---|
| AllStubs (42 bits), one per stub copy | 1,825 / 2,585 | 11.3 / 16.0 | 16.9 / 23.9 | 10.5 at the 99.9 % point |
| TrackletParameters (56 bits), one per seed | 316 / 780 (the OT study's sizing) | 2.0 / 4.8 | 2.9 / 7.2 | 4.2 |
| **total** | | | | **≈ 15 of the 54 (9 at the mean)** |

**The Apollo's FPGA-to-FPGA links [L].** TWEPP 2024 (J. Fulcher et al., "Design, Construction, and Testing of the
APOLLO ATCA Blades for Use at the HL-LHC", indico event 1381495, contribution 5988646, slides read from the PDF).
Command Module, 2 VU13P (-2 speed grade for the track finder):
- slide 9: "54 copper FPGA-FPGA links at up to 25 Gb/s", plus 2 reserved for the TCDS relay;
- slide 9: 112 optical links at up to 25 Gb/s on the board;
- slide 4: per FPGA, 56 FireFly channels and 56 copper inter-FPGA links;
- slide 27 (CM Rev3): "2 additional general-purpose 25 Gb/s GTY links between the two FPGAs (54 total)";
- the copper links were "tested at 25G to BER < 10⁻¹⁶" (slide 11).

### 2. Layout (A), split by stage, with the new chain

- **FPGA 1:** InputRouter, VMRouter and TrackletProcessor, as today. The prompt seeds are the hybrid's own.
- **What crosses:** all stub copies, plus the seed words: about 80 bits each with type and stub indices [E].
  That is 2,585 × 42 + 780 × 80 bits per 450 ns at the 99.9 % point, **16-17 links** [E].
- **Does the late FPGA hold all the forests? No** [E, OT cost basis]. At the working point (78 slots, 50 × 3,
  360 MHz, high-cost):
  - 5 pipelines of 431k LUTs each, plus duplicate removal (159k) and the track-quality stand-in (34k), come to
    **2.35M LUTs, 136 % of one VU13P**;
  - at 74 slots it is 2.25M (130 %); at 46 slots, 1.48M (86 %).
  - The pipelines are identical and independent (one seed per clock each), so **k of them can run on FPGA 1**,
    reading the seeds and stubs already there. Only their accepted tracks (≤ 70 per nonant-event, about 200 bits)
    cross to FPGA 2 for duplicate removal, track quality and output. The crossing stays at about 16 links, since the
    other pipelines' seeds still cross.
  - The best split at the working point is k = 2: FPGA 1 73 %, FPGA 2 86 % (table in section 5).
- **One pipeline is about one SLR.** At 78 slots and 50 × 3, a pipeline is 431k LUTs, as large as one SLR of a VU13P
  (432k; 302k at the 70 % guide). So each pipeline spans two SLRs, in either layout.

### 3. Layout (B), split by η

**3a. Ownership rules and the overlap [M].** Rule T(r) gives a seed to the half of its helix z at radius r. Rule Iz
uses the sign of its inner stub's z. Rule Inat uses the DTC side of its inner stub.

The overlap width is how far an FPGA must receive stubs across z = 0 so that every seed it owns finds all its needed
stubs: the two seed stubs, and every stub inside its tag-5 windows on each crossed barrel layer. It is the largest
over all 850,000 seeds, so no owned seed loses a stub in the sample.

| rule | overlap width L1 / L2 / L3 / L4 / L5 / L6 [cm] | stub copies sent to both | owned seeds per FPGA, 99.9 % (+ / −); whole nonant 761 | seeds formed and dropped by the non-owner, mean per FPGA | duplicate tracks per event with duplicate removal per FPGA (joint: 11.23) | output tracks on the other η link, per event (max \|η\|) |
|---|---|---|---|---|---|---|
| T25 | 20 / 24 / 33 / 43 / 68 / 96 | 25.4 % | 447 / 471 | 53-56 | 19.19 | 11.9 (0.72) |
| T40 | 27 / 17 / 15 / 21 / 32 / 46 | 16.8 % | 439 / 469 | 35 | 15.11 | 6.5 (0.68) |
| T55 | 31 / 22 / 12 / 14 / 22 / 31 | 16.4 % | 428 / 461 | 39 | 13.03 | 3.9 (0.68) |
| **T70** | **34 / 25 / 14 / 7 / 19 / 23** | **16.3 %** | **428 / 453** | **36-41** | **12.42** | **3.0 (0.32)** |
| T90 | 34 / 26 / 18 / 10 / 17 / 16 | 16.8 % | 440 / 450 | 42 | 11.92 | 2.2 (0.18) |
| T110 | 36 / 30 / 22 / 15 / 19 / 13 | 19.1 % | 440 / 448 | 48 | 12.60 | 2.4 (0.18) |
| T∞ (sign of tan λ, today's output-channel rule) | 36 / 32 / 28 / 24 / 31 / 34 | 21.6 % | 440 / 449 | 52-53 | 16.31 | 5.4 (0.23) |
| Iz (inner stub's z) | 34 / 26 / 21 / 38 / 82 / 69 | 26.6 % | 454 / 468 | 0 | 14.73 | 5.8 (0.50) |
| Inat (inner stub's DTC side) | 35 / 38 / 73 / 95 / 129 / 137 | 40.4 % | 456 / 426 | 0 | 44.92 | 38.5 (0.97) |

The tag-4 chain at price 50 gives the joint reference on files 8-10: 96.17 % efficiency, 3.05 fakes, 11.23 duplicates
per event. Per-FPGA duplicate removal changes neither efficiency nor fakes under any T rule.

- **The rule by the declared criterion: T70** (z at r = 70 cm). It has the smallest duplicated fraction, and the load
  is balanced: mean owned seeds 157.9 / 158.1 per nonant-event.
  - Its offset scan (owner = z at 70 cm ≥ b, b from −10 to +10 cm) keeps the duplicated fraction at 16.3-17.0 %, but
    moves the balance by 1 % per 2 cm. **The balanced boundary is b = 0**, as the detector's symmetry suggests.
  - T90 is the alternative: 0.5 points more duplicated stubs, half the cross-FPGA duplicates (+0.69 against +1.19 per
    event), and the narrowest output mismatch (|η| < 0.18).
- **What sets the width, for T70:**
  - seed stubs alone: 10 / 7 / 5 / 0 / 3 / 8 cm (5.5 % duplicated);
  - candidates actually found in the windows: 33 / 24 / 14 / 3 / 18 / 23 cm (16.1 %);
  - full window extent: 16.3 %;
  - tag-4 windows: 16.6 %;
  - allowing 1 seed in 10⁴ to lose a stub per layer: 15.5 %;
  - geometric bound (|z0| ≤ 22.5 cm and the largest window per layer): 33 / 26 / 23 / 31 / 46 / 35 cm.

  The L1 and L2 widths come from inward projections of outer seeds (z windows up to 19 cm at L1) on top of the
  luminous-region z0 spread.
- **Discs:** no seed of any rule crosses a disc on the other side (0 of 1,318,440 disc crossings). The overlap is
  barrel only.
- **Stub copies per FPGA** [M, T70]: 1,070 / 1,052 mean, 1,550 / 1,582 at the 99.9 % point, against 1,825 / 2,585 for
  the whole nonant. Each FPGA handles 58 % of the stubs.

**3b. Input routing [M, from `L1TOTStubDTC` and the TTDTC channel map].**

How the channel number maps to boards (`DataFormats/L1TrackTrigger/src/TTDTC.cc`, `L1Trigger/TrackerDTC/src/
Setup.cc`):
- A TFP channel c (0-47) is DTC board c % 24 = side × 12 + slot, of the nonant's own DTC region (c ≥ 24) or of the
  neighbouring one (c < 24, the φ overlap).
- Side 0 is +z, by the disc stubs. Today the 24 side-0 links would feed FPGA+ and the 24 side-1 links FPGA−.

Content of the 12 boards per side (L = barrel layer, D = disc):

| slot | content | slot | content |
|---|---|---|---|
| 0 | L1 flat (\|z\| < 15 cm), D1, D3, D5 PS | 6 | L4 (+ some L5) |
| 1 | L1 tilted (\|z\| 17-120 cm), D2, D4 | 7 | L5 |
| 2 | L2 (flat and tilted), D2 | 8 | L6 |
| 3 | D1, D3, D5 | 9 | L6, D3 |
| 4 | L3 flat (\|z\| < 34 cm), D2 | 10 | D1, D4 |
| 5 | L3 tilted (\|z\| > 36 cm), D4 | 11 | D2, D5 |

- **The flat PS rods are read out from either end.** In L1, L2 and L3 at |z| < 15, 25 and 34 cm, 48-58 % of the
  stubs at either z sign come through the side-0 DTCs (deviation 1). So the "+z" links carry −z flat stubs and the
  other way round.
- **With T70, 32 of the 48 links carry stubs that the other FPGA needs:** slots 0, 1, 2, 4, 6, 7, 8 and 9 of both
  sides, in both φ regions.
  - Share of each link's stubs the other FPGA needs: 6-21 % on the 2S barrel links, 15-39 % on the L1 and L2 links,
    58-62 % on the flat-L3 link.
  - On the flat-L3 link, 24-26 % of the stubs are needed by the other FPGA only.
- **Only 16 links are clean:** the disc slots 3, 10 and 11, and slot 5 (L3 tilted and D4).
- **Two ways to deliver.**
  - **(i) Duplicate DTC links.** Each FPGA takes 24 + 16 = 40 links; the FPGA has 56 FireFly receivers [L], so this
    fits on the Apollo. But every barrel DTC board would send a second link to each TFP, which doubles its TFP links
    (18 time slices × 2 regions today). I did not find the DTC's spare output capacity: an open question for the DTC
    side.
  - **(ii) Forward over the FPGA-to-FPGA links.** Filtered (only the stubs the other FPGA needs): 161 mean, 289 at the
    99.9 % point and 308 at most, stub copies per nonant-event per direction. That is 1.8 words per 360 MHz clock,
    **2 links each way** (4 of 54) [M counts, E links]. Unfiltered: 16 links each way (32 of 54). Either way, one more
    chip crossing sits before the seeding on both FPGAs.

**3c. Seeds and duplicates at the boundary [M].**
- **Rule:** each FPGA forms seeds from every stub it has, overlap included. The tracklet calculator computes the
  seed's z at r = 70 cm, and the FPGA keeps the seed only if it owns it. No cross-FPGA seed exchange is needed, and no
  owned seed misses a seed stub (0 of 850,000).
- **Cost:**
  - the non-owner forms and drops 36-41 seeds per nonant-event (mean), 12 % extra TrackletProcessor output;
  - the TrackletProcessors must be sized on 488 / 539 formed seeds per FPGA (99.9 %), against 428 / 453 owned;
  - the pipelines see owned seeds only.
- **Track duplicates across the boundary:** removal per FPGA leaves **+1.19 duplicate tracks per event** (11.23 →
  12.42, +11 %).
  - **The fix:** each FPGA sends the other its kept tracks with a stub across z = 0. That is 5.9 per event, 0.7 per
    nonant-event. The other FPGA drops its own copy when the received track ranks higher.
  - Every cross-FPGA pair has at least one such track (the shared stubs lie on one side), so this catches all of them.
  - **Cost [E]:** about 30k LUTs, negligible traffic, one more crossing at the end (about 150 ns).
  - The other choice is to accept the +1.19 per event.

**3d. Outputs.**
- **Today's rule:** the TFP sends 2 channels to each destination. The channel is the sign of the fitted track's
  cot θ (`L1Trigger/TrackFindingTracklet/src/TrackFindingProcessor.cc`: `channel_ = cot_ < 0. ? 1 : 0`) [L].
- **(B) maps onto this almost directly:** each FPGA drives one η-half link per destination (3 outputs each).
- **The exception:** with T70, 3.0 output tracks per event (1.4 %, all with |η| < 0.32) are owned by the FPGA of the
  other tan λ sign [M]. With T90, 2.2 per event, |η| < 0.18.
- **Two options:**
  - re-route them over the FPGA-to-FPGA links (negligible traffic, one crossing on the output of those tracks);
  - or define the channel as "the FPGA that found it".
- **The second option and the consumers.** The correlator emulator assigns a track's sector by its own η
  (`L1TCorrelatorLayer1Producer.cc`: `isec = phiSector + (eta >= 0 ? 9 : 0)`). Its barrel boards take both η halves
  (`l1ctLayer1_cff.py`: barrel regions −1.5 to 1.5), so tracks at |η| < 0.32 on the other link look harmless there.
  This needs the GTT, Correlator Layer 1 and GMT firmware owners' agreement; I did not check the GMT.

### 4. Displaced option and track quality

**Displaced seeds** [M overlap and counts on the ported front end, `dseedsP`; E costs].
- **Overlap.** With T70 the displaced seeds (|z0| < 27 cm, d0 free) need 37 / 28 / 23 / 32 / 46 / 35 cm across z = 0
  (35 / 28 / 23 / 32 / 45 / 33 cm for the seeds the filter keeps). This uses the prompt windows as a stand-in. Prompt
  and displaced together duplicate **22.6 %** of the stub copies, against 16.2 % for prompt alone.
- **Filter** (raw ported seeds, 99.9 % point, whole nonant 3,277 on files 8-10):
  - each half reaches 0.59 of that;
  - filter instances at 360 MHz: 21 for the board (A), 13 per FPGA (B, 26 in all).
- **After the filter** (whole nonant 99.9 % point 348; per half 250 / 289, a ratio of 0.83: the busy nonant-events are
  busy on both sides):
  - **3 displaced pipelines for (A), 2 per FPGA (4) for (B)**.
- **Placement.**
  - (A): triplet seeding and filter go on FPGA 1, which holds all stubs (88k LUTs, about 170 DSPs, `RESULTS.md` B3b).
    The 3 displaced pipelines go wherever there is room.
  - (B): each FPGA runs its half's triplets, filter and 2 pipelines.
- **Cost of a displaced pipeline:** a prompt one is the stand-in, since the displaced slots are not final: 0.43M LUTs
  at 50 × 3, 0.24M at 20 × 3. The TrackletProcessorDisplaced cost is not published.

**Track quality** (stand-in: the six-output network, 1,554 multiplications per track, 1,338 needing a DSP, about 33,600
LUTs, 33-46 clocks).
- **(A):** one copy on FPGA 2, after duplicate removal, as the hybrid's TrackQuality. At most 57 output tracks per
  nonant-event (99.9 %), so one track every 2 clocks is enough: 669 DSPs (5 % of FPGA 2). The tables below carry the
  conservative one-per-clock copy (1,338 DSPs, 11 %).
- **(B):** one copy per FPGA, each after its own duplicate removal. At most 34 kept tracks per FPGA per nonant-event,
  so one track every 4 clocks is enough: about 335 DSPs each. The DSP total is the same as (A); the LUTs are doubled.

### 5. Per-FPGA resources [E]

**Basis.**
- **Per pipeline** (from the OT study's `out/cost_p2c.json`, `cost_p2.json`, `cost.json`): LUTs at 12 per split node
  (high-cost case) or the low-cost case, 660 DSPs (78 slots), 54 block RAM, and 104 / 75 / 61 UltraRAM at 78 / 74 / 46
  slots.
- **Duplicate removal:** cells × 0.8k + 20k LUTs. 174 cells for the board; 115 per FPGA in (B), from each FPGA's 99.9 %
  point of accepted tracks [M].
- **Seeding:** the tracklet full sector (VM router through track builder: 398k LUTs, 1,696 DSPs, 554 block RAM, 200
  UltraRAM; arXiv:1910.09970 Tables 3-4, as in `RESULTS.md` C2). This is an **upper bound**, since it includes the
  matching steps.
  - In (B), each FPGA's seeding is put at 0.59 of it (its stub load share) or at the full amount. With the full
    amount, each FPGA keeps the whole tracklet module topology for its half.
- **(B) glue:** 30k LUTs per FPGA for the input filter and merge and the cross-FPGA duplicate check.
- **Track quality:** one copy at one track per clock per FPGA that has one.

**The working point (78 slots, 50 × 3, 360 MHz, high-cost):**

| layout, FPGA | LUTs | DSPs | block RAM | UltraRAM |
|---|---|---|---|---|
| (A) FPGA 1: seeding only | 0.40M (23 %) | 1,696 (14 %) | 554 (21 %) | 200 (16 %) |
| (A) FPGA 2: 5 pipelines + duplicate removal + track quality | **2.35M (136 %): does not fit** | 4,638 (38 %) | 270 (10 %) | 520 (41 %) |
| **(A) FPGA 1: seeding + 2 pipelines** | **1.26M (73 %)** | 3,016 (25 %) | 662 (25 %) | 408 (32 %) |
| **(A) FPGA 2: 3 pipelines + duplicate removal + track quality** | **1.49M (86 %)** | 3,318 (27 %) | 162 (6 %) | 312 (24 %) |
| **(B) each FPGA: seeding (0.59) + 3 pipelines + duplicate removal + track quality + glue** | **1.70M (99 %)** | 4,312 (35 %) | 487 (18 %) | 429 (34 %) |
| (B) each FPGA, seeding at the full stand-in | 1.87M (108 %) | 5,014 (41 %) | 716 (27 %) | 512 (40 %) |

**The other configurations** (larger FPGA's LUT share; (A) with the best number of pipelines moved to FPGA 1):

| configuration | pipelines (A) / (B) | (A) FPGA 1 / FPGA 2 | (B) each FPGA, seeding 0.59 / full |
|---|---|---|---|
| 78 slots, 20 × 3, 360 MHz | 5 / 3 + 3 | 51 % / 52 % (2 moved) | 65 % / 75 % |
| 78 slots, 50 × 3, 360 MHz, low-cost LUTs | 5 / 3 + 3 | 49 % / 50 % (2 moved) | 63 % / 72 % |
| 74 slots, 50 × 3, 360 MHz | 5 / 3 + 3 | 71 % / 83 % (2 moved) | 95 % / 105 % |
| 46 slots, 50 × 3, 360 MHz | 5 / 3 + 3 | 53 % / 56 % (2 moved) | 68 % / 78 % |
| 78 slots, 20 × 3, 240 MHz | 8 / 5 + 5 | 78 % / 66 % (4 moved) | 93 % / 102 % |
| 78 slots, 50 × 3, 240 MHz | 8 / 5 + 5 | 123 % / 111 % (4 moved) | 148 % / 158 % |

- **What decides it is the pipeline count.** Each half's 99.9 % seed point is 0.595 of the whole nonant's [M], which
  is 464 of the OT study's 780. That needs 3 pipelines at 360 MHz (capacity 486) on each FPGA, against 5 for the
  board: +1 pipeline, 0.43M LUTs at 50 × 3. At 240 MHz it is 5 + 5 against 8.
- **Then the duplicated seeding:** between 0.59 and 1.0 of the seeding per FPGA, against 1.0 once in (A).
- DSPs (≤ 41 %), block RAM (≤ 27 %) and UltraRAM (≤ 41 %) do not bind in either layout at 360 MHz.
- **Displaced option** (20 × 3 forests, where the prompt chain fits): +0.80M LUTs for (A) (3 pipelines + filter),
  which takes it to about 75 % per FPGA. For (B) it is +0.53M per FPGA (2 pipelines + filter), about 96 % per FPGA.

### 6. FPGA-to-FPGA traffic and latency

| | (A) split by stage, 2 pipelines on FPGA 1 | (B) split by η, rule T70 |
|---|---|---|
| traffic [M counts, E words] | all stub copies (42 bits; 16.0 per 360 MHz clock at the 99.9 % point) + seeds of the FPGA-2 pipelines (2.9 per clock) + accepted tracks of the FPGA-1 pipelines (0.4 per clock): **≈ 16 of 54 links (30 %)** | overlap and misrouted stubs, filtered: 1.8 per clock each way, **2 + 2 links** (or 16 + 16 unfiltered); boundary tracks for the duplicate check: 0.7 per nonant-event; output re-route: 0.3 per nonant-event; **≈ 4-5 of 54 links** (prompt + displaced: about 3 + 3) |
| chip crossings on the latency path | **1** (seeds and stubs before the FPGA-2 pipelines, or tracks after the FPGA-1 pipelines; the same one crossing as the hybrid) | **0-2**: input forwarding (0 if the DTCs send duplicate links) + the cross-FPGA duplicate check (0 if +1.19 duplicates per event are accepted) |
| added latency [E] | ≈ 150 ns | 0-300 ns + about 10 clocks of filtering (28 ns) |
| serialization | none beyond a clock or two: no link carries more than 1 word per clock | the same |
| SLR crossings [E] | each 431k-LUT pipeline spans 2 SLRs; 1-2 registered clocks per crossing (3-6 ns at 360 MHz); stub stores broadcast to pipelines in several SLRs | the same |

- **Chip-crossing latency [L]:** arXiv:1910.09970 (Table 2) budgets 150 ns per link step. Its demonstrator measured
  316.7 ns for a 10 Gb/s, 8b/10b fibre link. No published number for the Apollo's copper 25 Gb/s FPGA-to-FPGA links
  was found, so 150 ns is used for each crossing [E].
- **Crossing counts.**
  - (A) has the same single crossing as the hybrid's own split. It is row 4 (≈ 150 ns) of the hybrid's stage table
    in `RESULTS.md` C2, but it is not in the phase-1 end-to-end sum of `RESULTS.md` section 6 (2.99-3.06 µs). Add
    about 0.15 µs there for both the hybrid and this chain.
  - (B) needs one crossing before the seeding unless the DTC links are duplicated, and a second one at the end for the
    duplicate check.

### 7. Risks

**(A) split by stage.**
1. The replacement does not fit on the late FPGA. The pipeline bank must be split (2 of 5 beside the seeding), so the
   two FPGAs run different firmware with an asymmetric load.
2. The working point is over the 70 % guide on FPGA 2 (86 %), as in any layout. It needs 20 × 3 forests, the low-cost
   LUT mapping, or fewer slots.
3. The seeding cost is unknown: 0.40M is an upper bound. If it is much smaller, 3 pipelines fit on FPGA 1.
4. The crossing carries every stub copy (30 % of the links); a link fault stops the board.

**(B) split by η.**
1. The flat PS barrel rods reach the TFP through both sides' DTCs, so 32 of 48 links carry stubs for the other FPGA.
   Duplicate DTC links need DTC output capacity, not verified. Forwarding needs a crossing before the seeding.
2. One extra pipeline from rounding (3 + 3 against 5 at 360 MHz; 5 + 5 against 8 at 240 MHz). The tracklet module
   topology is possibly duplicated.
3. 16 % of the stub copies are handled twice (23 % with displaced seeds). The non-owner forms and drops 12 % extra
   seeds.
4. +1.19 duplicate tracks per event without a cross-FPGA check; with it, a second crossing.
5. The output channel rule changes for 1.4 % of tracks at |η| < 0.32, unless they are re-routed.
6. The overlap depends on the windows, which are still being tuned (tag 4 → 5 changed it by 0.3 points). Wider
   inward z windows at L1 widen it.
7. **Advantage:** both FPGAs run the same firmware, mirrored, and the output halves map onto the FPGAs.

### 8. Recommendation and main uncertainty

**Recommendation: (A), split by stage, with the replacement's pipelines shared between the FPGAs**: the seeding and 2
of the 5 pipelines on FPGA 1, 3 pipelines with duplicate removal, track quality and outputs on FPGA 2. By the declared
criterion:
- larger FPGA at 86 % against 99 % for (B) at the working point;
- FPGA-to-FPGA traffic 16 of 54 links, under half;
- added latency one crossing, about 150 ns, under 0.3 µs.

The configurations that fit the 70 % guide (20 × 3 forests, or the low-cost LUT mapping) fit in (A) at about 50 % per
FPGA, against 63-75 % for (B). The displaced option widens the gap: 3 pipelines against 4, and the overlap grows to
23 %.

**Main uncertainty: the seeding's real resource cost on FPGA 1.**
- The 0.40M-LUT stand-in is the whole tracklet sector, matching included, so it is an upper bound. It sets how many
  pipelines fit beside the seeding in (A), and how much (B) pays for duplicating it.
- Second: the forest LUT cost per split node (12 against the low-cost mapping). Only a synthesis settles it.
- **Where (B) could still be preferred:** if the seeding is cheap and the DTCs can send duplicate barrel links, (B)'s
  penalty shrinks to the extra pipeline and the cross-FPGA check. Its identical firmware on both FPGAs could then
  outweigh about 0.4M LUTs.

### Files

- Plan, deviations and results: this file.
- Code (`~/smartpixels/scratch_local/ot_tf_two_fpga/`):
  - `overlap.py`: stub inventory, seeds, crossings and candidates per file;
  - `dtcmap.py`: DTC board content;
  - `analysis.py`: widths, duplication, routing, seeds per FPGA and offset scan; stages `widths`, `dup <f>`,
    `report`;
  - `prechain.py`: the tag-4 chain before duplicate removal, read-only use of the OT study's code;
  - `dupcross.py`: duplicate removal joint and per FPGA, output channel;
  - `dispov.py`: displaced overlap;
  - `dupwidths.py`: duplicated fraction for combined widths;
  - `costs.py`: per-FPGA resources;
  - `web/pdftext.py`, `web/cidfix.py`: stdlib PDF text extraction of the sources;
  - `run_lane.sh` and `childwrap.py`: copies of the OT study's lane wrapper, pointed at this folder.
- Outputs (`out/`): `ov_ttbar_f{08,09,10}.npz`, `dtcmap_ttbar_f08.json`, `widths.json`, `dup_f{08,09,10}.npz`,
  `analysis.json`, `pre_p2_price50_ttbar_f{08,09,10}.npz`, `dupcross.json`, `dispov.json`, `dupwidths.json`,
  `costs.json` (about 105 MB in all).
- Logs: `logs/`. Lane jobs peaked at 1.35 GB (`dispov.py`). One run of `analysis.py` was stopped by the guard at
  1.42 GB and restructured into stages (no output kept from it).

---

## Update: the 62-slot baseline (written Thu Nov 26 01:04 CST 2026)

**The change (coordinator, relaying the physicist).**
- D2 and D4 are capped at 8 slots, so the prompt baseline is 8 6 4 4 6 7 3 8 4 8 4 = **62 slots**, still 50 × 3 forests
  at 360 MHz.
- The OT study measured no loss from the cap: 95.98 % efficiency again, 2.47 fake tracks per event (`RESULTS.md`,
  phase-2 answer 2).
- The windows are unchanged, so the overlap, routing, seed and duplicate numbers of sections 1-3 stand. This is a desk
  step only (`costs.py 62` → `out/costs62.json`), with no lane job.

**Cost basis [E].**
- **Per pipeline.** `cost_p2c.json` holds only 78-slot rows, so I recomputed the per-pipeline cost with the OT study's
  own `cost.py` formula: forest LUTs per slot (12 per split node, or the low-cost 1.5 per node + 20 per tree), 1.25k
  per slot, 10k for the fit, and 110 + 3 per slot + 316 DSPs. The node counts are those of `rk_n{50,20}_p2c_nodes.json`.
  - The formula reproduces the file's 78-slot pipeline exactly (431,224 LUTs, 660 DSPs).
  - At 62 slots, a pipeline is **345.5k LUTs** (50 × 3), 191.5k (20 × 3) or 181.7k (50 × 3, low-cost), and 612 DSPs.
  - The 5-pipeline replacement with duplicate removal is 1.89M LUTs, which matches `RESULTS.md`'s "1.89M (55 %)".
- **UltraRAM:** kept at the 78-slot 104 per pipeline. The coefficient sets addressed do not depend on the slot cap.
- **Duplicate removal:** 174 cells, the 99.9 % point of `final_p2c_cap8_n50_ttbar_f08` (174.7).
- **Displaced option, per `RESULTS.md` B6:**
  - pipelines (55 slots): 286k LUTs at 50 × 3, about 167k at 20 × 3 (from its 0.56M add-on), 160k in the low-cost case;
  - 617 DSPs, 54 block RAM and 127 UltraRAM per pipeline;
  - filter 4.2k / 1.67k / 1.52k LUTs per instance;
  - duplicate-removal bank +24k LUTs.
  - With this study's measurements: (A) needs 21 filter instances and 3 displaced pipelines; (B) needs 13 instances and
    2 pipelines per FPGA. In (B) the seeding share is 0.61, because prompt plus displaced duplicate 22.6 % of the stub
    copies.
- **Everything else** as in section 5: the seeding stand-in is an upper bound, the track-quality stand-in is one copy at
  one track per clock, and (B) carries 30k LUTs of glue.

**Prompt only, 62 slots** (LUT share of one VU13P; DSPs, block RAM and UltraRAM in `out/costs62.json`):

| layout, FPGA | 50 × 3 (high-cost) | 20 × 3 | 50 × 3, low-cost LUTs |
|---|---|---|---|
| (A) all late stages on FPGA 2: FPGA 1 (seeding) | 0.40M (23 %) | 0.40M (23 %) | 0.40M (23 %) |
| (A) all late stages on FPGA 2: FPGA 2 (5 pipelines + duplicate removal + track quality) | **1.92M (111 %): does not fit** | 1.15M (67 %) | 1.10M (64 %) |
| **(A) best split, 2 pipelines on FPGA 1: FPGA 1** | **1.09M (63 %)** | 0.78M (45 %) | 0.76M (44 %) |
| **(A) best split: FPGA 2 (3 pipelines + duplicate removal + track quality)** | **1.23M (71 %)** | 0.77M (44 %) | 0.74M (43 %) |
| (B) each FPGA (3 pipelines), seeding at 0.59 | 1.45M (84 %) | 0.98M (57 %) | 0.95M (55 %) |
| (B) each FPGA, seeding at the full stand-in | 1.61M (93 %) | 1.15M (66 %) | 1.12M (65 %) |

The best split is 2 pipelines on FPGA 1 in all three configurations. With 3 on FPGA 1 at 50 × 3, FPGA 1 reaches 83 %.

**Prompt plus the filtered displaced option, 62 slots** (best split over prompt and displaced pipelines in (A)):

| layout, FPGA | 50 × 3 (high-cost) | 20 × 3 | 50 × 3, low-cost LUTs |
|---|---|---|---|
| (A) FPGA 1 | 1.69M (98 %): seeding, filter, 1 prompt + 3 displaced pipelines | 1.01M (58 %): seeding, filter, 3 prompt pipelines | 0.98M (56 %): seeding, filter, 3 prompt pipelines |
| (A) FPGA 2 | 1.60M (93 %): 4 prompt pipelines, duplicate removal, track quality | 1.10M (64 %): 2 prompt + 3 displaced pipelines, duplicate removal, track quality | 1.06M (61 %): 2 prompt + 3 displaced pipelines, duplicate removal, track quality |
| (B) each FPGA (3 prompt + 2 displaced pipelines, 13 filter instances), seeding at 0.61 | 2.11M (122 %) | 1.37M (80 %) | 1.33M (77 %) |
| (B) each FPGA, seeding at the full stand-in | 2.26M (131 %) | 1.53M (88 %) | 1.48M (86 %) |

- DSPs stay at or below 51 % and block RAM at or below 31 % everywhere. UltraRAM reaches 54-60 % on each (B) FPGA with
  displaced pipelines, and 46-54 % on the busier (A) FPGA.
- The triplet seeding itself (TrackletProcessorDisplaced) is not published and is in neither layout's numbers.
- In (A) with displaced, the filtered displaced seeds cross to FPGA 2 when their pipelines sit there: 2.2 words per
  clock at the 99.9 % point, about 1-2 more links. The total stays near 18 of 54.

**Does the recommendation change? No.** By the declared criterion at the new baseline (62 slots, 50 × 3, high-cost):
- (A) with 2 of the 5 pipelines beside the seeding puts the larger FPGA at 71 % (FPGA 1 63 %), against 84-93 % for (B);
- traffic stays at about 16 of 54 links;
- added latency stays at one crossing of about 150 ns.

**What the cap changes:**
- **(A) is now at the 70 % guide** (71 % on FPGA 2), not 16 points over it.
- **All late stages on FPGA 2 still do not fit** (111 %). The pipeline split is still needed at 50 × 3. With 20 × 3
  or the low-cost mapping it is no longer required (64-67 %), but the 2 + 3 split balances both FPGAs at 43-45 %.
- **Prompt plus displaced** fits under the guide only with 20 × 3 or the low-cost mapping, and only in (A): 56-64 % per
  FPGA, against 77-88 % for (B). At 50 × 3, prompt plus displaced does not fit in either layout ((A) 98 % / 93 %).
- **(B)'s penalty** is unchanged: one extra pipeline, duplicated seeding, the routing of the flat-rod links. With
  displaced it grows to 2 extra pipelines' worth (3 + 2 per FPGA against 5 + 3).

**The main uncertainty is the same:** the seeding's real cost. If it is well below the 0.40M upper bound, FPGA 1 can
take a third pipeline or the displaced pipelines, and (B)'s duplicated seeding costs less.
