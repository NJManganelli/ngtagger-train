# Preprocessing the SmartPixels clusters before the tracks arrive: what it costs and what it saves

> In this file "2 × 2" and "3 × 3" are blocks of grid cells of the cluster store, not sets of cluster combinations; for those see the naming key at the top of `doc-archive/br-gbl/TRAINING_STUDY.md`.

2026-11-22, 06:28 CST (clock read with `date`). Desk study with two small read-only measurements. No code changed
outside the scratch folder, nothing built, nothing trained.

**Labels on every number:**
- **[L]** looked up (source given, list at the end);
- **[F]** read from a local file (path and line given);
- **[M]** measured here (how: section "Measurements");
- **[E]** estimated (arithmetic given).

Clocks are 240 MHz (4.17 ns). "Processor" = one SmartPixels processing device for one phi sector (one of 9) in one of
the 18 time slices: one event every 450 ns = 108 clocks. "Lane" = one copy of the per-cluster logic. "Cell" = one
element of a grid in (phi, z) on a barrel layer or (phi, r) on a disc.

**Said plainly: how the SmartPixels system receives and organises its clusters is not specified to me.** Everything
below is the consequence of stated assumptions. Clusters never go to the track-finding processors, and nothing here
assumes they do.

## Answer first

1. **The cluster flow is about 400 times the track flow, and it decides the cost.**
   - 73.4k clusters per event on the 8 surfaces [M], 8.2k per 40° sector (9.3k with the clusters a sector's tracks
     need from its neighbours, for ±0.05 rad) [M].
   - If the clusters are time-multiplexed like the tracks, one processor ingests **75-86 clusters per clock on
     average and 103-118 at the 99.9 % point** (147 for ±0.15 rad) [M], against 1.93 tracks per clock at link capacity
     and 0.19 on average [F].
   - That is **about 40-80 input links of the 25 Gb/s class per processor** (at 32-64 bits per cluster) out of the
     128 transceivers of the device, and as many preprocessing lanes [E].
2. **The idle DSPs are not the resource this needs.** The SmartPixels outputs are 4-7 bits each, so most per-cluster
   transforms are table lookups. Preprocessing needs **about 300-1,900 DSPs (2-16 % of 12,288), 60-220k LUTs
   (3-13 %), and 480-770 of the 1,280 UltraRAM blocks** for a store that a track can address directly [E]. The LUTs
   are what the scoring forests already compete for.
3. **Against the existing latency estimate, preprocessing saves about 5 clocks: 110-131 becomes about 105-126 (top
   choice), 123-146 becomes about 118-141 (9-fit form)** [E]. The reason is that the existing estimate already
   assumed a cluster store filled before the tracks arrive and a cheap local-frame projection.
4. **What preprocessing really buys is that it makes that assumption true for the inputs the forests were trained
   on.** The trained inputs are global-frame differences at each cluster's own radius [F]. Formed on the track path
   instead, they would add about 3-12 clocks in each of the two steps (chain about 116-155 and 129-170 clocks) and
   2,700-5,400 DSPs [E].
5. **About 95 % of the per-track path does not shrink:** the two scoring forests (27-32 clocks), the two fits (about
   40), the nearest-cluster selection (13-16), the two fetches (6-8), receive and output (5-10) [F, E].
6. **Worth doing, in this order:** the grid store (e) (required, not optional); global position with the radius
   offset and ladder bit (a, d); the direction in the global frame (b, a table); the per-module constants of
   alignment and drift (c). **Not worth doing:** pre-sorting inside a cell (f).
7. **One thing I did not expect to find, and which is outside the question:** the cluster rate per module (17-86 Gb/s
   at 22-37 bits per cluster) is 2-11 times what a standard Inner Tracker module's electrical links carry (up to
   7.7 Gb/s [L]). Either the SmartPixels readout is different or clusters are reduced on the detector. That factor
   scales every number in this document.

## 1. The cluster data flow

### 1.1 Clusters per event, per sector, per surface [M]

TTbar, 200 pileup, study tier, files 1, 2, 3, 5, 7, 8, 9, 10: 800 events, 7,200 sector-events. Sectors: 9 equal
40° intervals in the cluster's global phi (where the real sector boundaries lie I did not look up; it does not change
the counts).

| per event | IL1 | IL2 | IL3 | IL4 | ID1 | ID2 | ID3 | ID4 | all |
|---|---|---|---|---|---|---|---|---|---|
| mean | 9,091 | 7,313 | 5,865 | 5,129 | 10,433 | 11,225 | 11,872 | 12,435 | 73,362 |
| 99 % of events at most | 11,538 | 9,319 | 7,469 | 6,489 | 13,273 | 14,331 | 15,174 | 15,876 | 93,428 |
| largest of 800 | 12,642 | 10,221 | 8,173 | 7,140 | 14,721 | 15,793 | 16,662 | 17,302 | 102,654 |

The means agree with the census (9.1k, 7.3k, 5.9k, 5.1k, 10.4k, 11.2k, 11.9k, 12.4k, 73.4k) [F:
`fisher-condensate/README.md` line 160]. 37 % of the clusters are on the barrel, 63 % on the discs.

| per sector and event | IL1 | IL2 | IL3 | IL4 | ID1 | ID2 | ID3 | ID4 | all |
|---|---|---|---|---|---|---|---|---|---|
| mean | 1,010 | 813 | 652 | 570 | 1,159 | 1,247 | 1,319 | 1,382 | 8,151 |
| 99.9 % at most | 1,385 | 1,132 | 917 | 825 | 1,629 | 1,733 | 1,835 | 1,922 | 11,132 |

A sector's tracks also need clusters just outside its 40°, because a track bends between the radius that defines its
sector and the inner tracker. Two examples [E for the angle, M for the counts]:
- ±0.05 rad: the bend of a 2 GeV track between the beam line and 16 cm (0.16 m / (2 × 1.75 m));
- ±0.15 rad: the same between 3 cm and a reference radius near 55 cm (my assumption for where the track finder
  defines the sector; not looked up).

| all 8 surfaces, per sector and event | mean | 90 % | 99 % | 99.9 % | largest |
|---|---|---|---|---|---|
| 40° exactly | 8,151 | 9,305 | 10,401 | 11,132 | 12,029 |
| 40° ± 0.05 rad | 9,315 | 10,642 | 11,869 | 12,789 | 13,832 |
| 40° ± 0.15 rad | 11,646 | 13,273 | 14,852 | 15,821 | 17,123 |

Modules [M]: 1,728 distinct modules produced clusters (IL1 216, IL2 216, IL3 180, IL4 252, each disc 216). The whole
Inner Tracker has 3,892 [L]. Clusters per module and event: IL1 42 on average (99.9 %: 102), IL2 34, IL3 33, IL4 20,
discs 48-58 (99.9 %: 133-146).

### 1.2 Ingest rate of one processor

**Assumption used unless stated: the clusters reach the processors time-multiplexed like the tracks**, i.e. a
processor receives the clusters of its sector for its own time slice only, one event per 450 ns.

| clusters per 240 MHz clock (per event ÷ 108) [M ÷ E] | mean | 99 % | 99.9 % | largest |
|---|---|---|---|---|
| 40° exactly | 75 | 96 | 103 | 111 |
| 40° ± 0.05 rad | 86 | 110 | 118 | 128 |
| 40° ± 0.15 rad | 108 | 138 | 147 | 159 |

- For comparison: 1.93 tracks per clock at link capacity, 0.19 on average [F:
  `fisher-condensate/explained/hardware.md` lines 93-95].
- The whole system: 73.4k × 40 MHz = 2.9 × 10¹² clusters per second, i.e. 12,200 clusters per 240 MHz clock [E].
  This number does not depend on how the system is organised.

### 1.3 What this implies

**Bits per cluster [F, E].**
- The four outputs: 4 fields of 4 to 7 bits = 16-28 bits [F: the task; `spix-output-bits/README.md` lines 1-50].
- The positions are coded inside a 2.4 mm × 2.4 mm subarea [F: same file, lines 9-10, 20 and 28]. A module is
  33.8 × 43.4 mm (IL1: 16.8 × 21.5 mm) [M], so a subarea address is 6-9 bits (7 × 9 to 15 × 19 subareas) [E].
- A module address: 11 bits for the 1,728 modules seen, 12 bits for 3,892 [E].
- So: 16-28 bits on a link that serves one subarea; 22-37 bits on a link that serves one module; **33-49 bits once
  clusters of different modules share a link.**

**Input links per processor [E].** One 25 Gb/s link carries 156 words of 64 bits per 450 ns [F:
`HARDWARE_ESTIMATE.md` lines 214-218].

| packing | clusters per link per event | links for the 99.9 % point: 40° / ± 0.05 / ± 0.15 rad |
|---|---|---|
| one cluster per 64-bit word | 156 | 72 / 82 / 102 |
| 48 bits (4 clusters in 3 words) | 208 | 54 / 62 / 77 |
| 32 bits (2 per word; only if most of the address is implied by the link) | 312 | 36 / 41 / 51 |

- The device has 128 transceivers [F: `HARDWARE_ESTIMATE.md` line 89]; the tracks use 2.
- A link sized for the 99.9 % point is 73 % full on average.
- System, 162 processors, ± 0.05 rad: about 6,600-13,300 cluster links [E]. As a rate: 2.9 × 10¹² × 48 bits = 141 Tb/s.

**Parallel preprocessing lanes [E].** 103-147 clusters per clock at the 99.9 % point.
- A link delivers 1.5 words per 240 MHz clock, so 1.5-3 clusters per clock.
- One lane per link at the link clock (360 MHz, one cluster per clock at one cluster per word), or 2-3 lanes per
  link at 240 MHz. Either way **about 100-150 cluster-per-clock lanes per processor.**

**Storage [E].**
- One event of one sector: 12.8k clusters at the 99.9 % point (± 0.05 rad), 13.8k at most seen: provision 16k.
- Events in flight: 3-10, set by when the clusters arrive (section 4).
- As a plain list at 72 bits per preprocessed cluster: 1.2 Mb per event, 4-12 Mb in all: small.
- As a grid that a track can address in one read (section 2 e): about 8 Mb per event, 480-770 UltraRAM blocks.

**The front-end side, which I was not asked about but which sets the rate [E from M and L].**
- Per module: 20-58 clusters per event × 22-37 bits × 40 MHz = 17-86 Gb/s.
- A standard Inner Tracker module has up to 6 electrical links of 1.28 Gb/s = 7.7 Gb/s [L: Vertex 2025 talk, through
  a search summary].
- So "every cluster, every crossing, 16-28 bits" is 2-11 times more than those links carry. If clusters are reduced
  on the detector by a factor f, every link, lane and memory number here divides by f.

### 1.4 What the physicist must supply

1. Whether every cluster leaves the detector at 40 MHz, or a selection (and its factor).
2. How clusters are grouped on links: per subarea, per module, per region; the word format; the order of arrival
   inside an event (by module? by time?).
3. Whether the clusters are time-multiplexed into 18 time slices before the processors, and where.
4. When an event's first and last cluster reach the processor, relative to the collision (section 4).
5. Which phi defines a track's sector, and the overlap between neighbouring sectors.
6. The bits per output (4-7) and whether the positions are relative to a subarea.
7. Whether the on-sensor network's x and y already contain the Lorentz drift (section 2 c).

## 2. What can be computed per cluster before any track arrives

**Conclusion.** Four of the six items are worth doing and cost mostly tables and lanes, not DSPs. Together they take
12-25 clocks per cluster [E], which is not on the track path.

| item | per-cluster operations | DSPs per cluster | memory | clocks | uses | removes from the track path |
|---|---|---|---|---|---|---|
| (a) global position | barrel: one table in local x, 2 additions; disc: r and phi from x, y | barrel 0; disc 4-5 (0 with a shift-and-add rotator) | module table, about 1 Mb | barrel 2-3; disc 10-16 | tables; DSPs on discs | the module lookup and local-frame step of the projection: 5 clocks |
| (b) global direction | one table addressed by the two angle codes, 1 addition | 0 (6-10 if done as arithmetic) | 0.5-7 block RAMs per lane (5-7 bits per angle) | 2 | tables | the predicted local angles: 4-8 multiplications per module per track |
| (c) alignment and drift constants | offsets: additions; small rotations and sensor curvature: products with x, y | 4-10 | inside the module table | 3-4 | DSPs | nothing in clocks; it is needed for precision |
| (d) ladder bit and radius offset | read from the module table; radius offset from the table of (a) | 0 | 6 bits in the cluster word | 0 | tables | the ladder comparison (0-1 clock) and a per-cluster multiplication (0-3 clocks) |
| (e) grid store | cell address, occupancy counter, write | 0 | 480-770 UltraRAM blocks | 4-5 | memory, LUTs | nothing against the estimate (already assumed); everything against no store |
| (f) pre-sorting inside a cell | – | – | – | – | – | nothing: the order needed depends on the track |

### (a) Local to global position

**What is needed.** The scoring forests and the fit take differences in the global frame, with the track projected
to each cluster's own radius (barrel) or z (discs) [F: `TRAINING_STUDY.md` line 138;
`window_occupancy/README.md` lines 64-67].

- **Barrel module (flat, along z)** [E]:
  - z = module z ± local y: one addition.
  - phi − module phi and radius − reference radius depend on local x only: one table of 2¹¹ addresses × 26 bits
    (53 kb) per ladder group, 8 groups. No multiplication.
  - 2-3 clocks.
- **Disc module** [E]: r and phi from two local coordinates.
  - With DSPs: a reciprocal table, then 4-5 multiplications; 10-12 clocks.
  - Without DSPs: a shift-and-add rotator, about 500-1,000 LUTs, 14-16 clocks.
  - The latency does not matter here.
- **Module table** [E]: reference phi, z or radius, orientation, ladder bit, alignment and drift constants, and the
  decoding of the four outputs by location: about 250 bits per module, 1 Mb for 4,000 modules (28 block RAMs of
  36 kb per copy). A lane that serves fixed modules holds only their part.
- **Stored word** [E]: phi, z (or r) to 3-10 µm inside the cell (10 bits each), radius offset index 5 bits, ladder
  bit, two directions of 8-10 bits, flags: 45-52 bits. It fits one 72-bit memory word, with room to keep the
  received codes.
- **What it removes:** in the existing estimate the projection ends with "module lookup 2, local frame 3" clocks and
  4-8 multiplications per module [F: `HARDWARE_ESTIMATE.md` lines 370-373]. With global clusters the track only
  needs phi and z at reference radii: those 5 clocks go.
- **If not done:** the transform sits on the track path for every fetched candidate: +3 clocks (barrel) to +12
  (discs) in each step.

### (b) The cluster's direction in the global frame

- With 4-7 bits per angle, the pair of codes is 8-14 bits. One table per module orientation turns it into the two
  global direction numbers; adding the module phi finishes it [E].
  - 5 + 5 bits: 16 kb per lane. 6 + 6 bits: 65 kb. 7 + 7 bits: 262 kb (7 block RAMs per lane, 27 % of the device's
    block RAM at 100 lanes).
  - The decoding by link location (each sensor has its own offset and scale [F: `spix-output-bits/README.md`
    lines 11-13]) can be folded into the same table.
- **On the discs the stored form must stay bounded.** The global azimuth and cot θ of the direction are not usable
  there (68 % half-widths 1.56 rad and 4.4) [F: `fisher-condensate/README.md` lines 150-154]. Store the polar
  angle and the sin θ-weighted azimuth difference, or the two slopes against z.
- **What it removes:** the track's direction in the global frame is one more constant multiplication (phi0 − r/R) and
  tan λ itself. The angle differences become 2 subtractions per candidate; no predicted local angles per module.
- The angles are placeholders; this is about the machinery only.

### (c) Per-module alignment and drift corrections

**What such corrections are in pixel reconstruction.**
- **Position and orientation of each module:** 3 shifts and 3 rotations, from track-based alignment [L:
  arXiv:1403.2286 §4.2].
- **Sensor curvature:** 3 more parameters per sensor (up to 9 in all). In the usual form the hit is corrected by
  −w(u, v) × tan(track angle) in each local direction [L: same, §4.2].
- **Lorentz drift:** the charge drifts sideways in the magnetic field, shifting the measured position by a fixed
  amount per module, with a sign that follows the module's orientation. It is calibrated per group of modules, and
  alignment absorbs what is left [L: same, §5; the shift formula itself is from memory, not looked up].
- **Position from the charge shape:** standard reconstruction corrects the position with the cluster's size, charge
  and the track angle. Here the on-sensor network gives x and y directly, and no size or charge is sent.

| correction | constant per module? | needs the track angle? | before the tracks? |
|---|---|---|---|
| shifts, rotations | yes (changes run to run, not event to event) | no | **yes**: additions and 2-5 small products |
| Lorentz drift | yes per module group, slowly varying | no | **yes**: one addition, or inside the shift |
| sensor curvature, usual form | – | yes | no |
| sensor curvature, as a radius (barrel) or z (disc) offset of the cluster | yes | no | **yes**: w(x, y) is 5-6 products; see below |
| residual position bias against incidence angle | – | yes | only with the on-sensor angles, as an option |

- **Curvature without the track angle** [E; my reasoning]: the track-angle factor appears only when the hit is moved
  onto the flat nominal plane. If the cluster keeps its true 3-D position, the curvature is a radius offset (barrel)
  or a z offset (disc), and it joins the radius offset of (d). On the discs the z offset must then be multiplied by
  the track's dr/dz on the track path.
- **The on-sensor angles as a substitute for the track angle: an option, not a fact.** A correction table addressed
  by the two angle codes could be applied before the tracks. Whether the angles are good enough is a detector
  question that the placeholder angles cannot answer.
- **Unknown:** whether the network's x and y already include the Lorentz drift (item 7 of section 1.4).

### (d) Ladder bit and radius-dependent factor

- **Ladder bit:** one bit per module (inner or outer ladders; layers span 2.75-3.82, 5.90-6.94, 10.20-11.32 and
  14.40-15.49 cm [M]; splits at 3.1, 6.25, 10.6, 14.75 cm [F: `TRAINING_STUDY.md` line 1311]). Stored in the module
  table, copied into the cluster word. It replaces "one comparison of the cluster's module identity" on the track
  path [F: line 1446]: 0-1 clock.
- **Radius offset inside a ladder group:** a flat module's radius varies by 0.6-1.4 mm across its width (from the
  half-widths 8.4 and 16.9 mm at radii 27.5-144 mm) [E from M].
  - It matters: Δz = offset × tan λ is up to 1.4 mm × tan λ, against a z error of 17-26 µm [F: line 1298].
  - It is a product of a cluster number and a track number, so it cannot be finished before the track.
  - **It can be made free in clocks:** store the offset as a 5-bit index (steps of 19-44 µm, 5-13 µm × tan λ of
    rounding). The track path forms the 32 multiples of tan λ and of the curvature by additions while the memory is
    being read; each candidate then needs a multiplexer, not a multiplier [E].
  - Otherwise: 2 narrow multiplications per candidate and +2-3 clocks in each step.
- The track is projected to both reference radii of a layer in parallel (2 constant multiplications more per layer).

### (e) A grid store addressed by the track

**The idea.** Each surface has a grid in (phi, z) or (phi, r). A cell holds up to K clusters in K memories read in
the same clock. The track's projection gives the cell address by dropping low bits. The 2 × 2 cells nearest to the
projection are read at once; with the grid split into 4 interleaved parts (even and odd in each direction), any
2 × 2 block touches each part once, so no copies are needed for the neighbours.

**Window sizes to match** (half-widths, 98 %) [F: `window_occupancy/tables.md`; `TRAINING_STUDY.md` lines 936-949]:

| surface | OT-only window, central | OT-only, forward | after step 1, two outer clusters | after step 1, one / none |
|---|---|---|---|---|
| IL1 | 1.7-2.0 × 3.9-7.5 mm | 3.4-4.7 × 22-42 mm | 0.49 × 2.2 mm | 1.3 × 9.2 / 3.6 × 45 mm |
| IL2 | 1.4-1.7 × 3.6-6.3 mm | 3.1-3.6 × 17-21 mm | 0.18 × 0.52 mm | 0.83 × 5.1 / 2.8 × 30 mm |
| IL3 / IL4 | 0.8-1.2 × 2.8-5.6 mm | 1.9-2.6 × 9-22 mm | – | – |
| ID1 / ID2 | – | 2.3-3.7 × 5.8-12 mm | 0.5-0.8 × 1.1-1.7 mm | 0.9-1.1 × 2.6-3.1 / 2.3-2.4 × 8.5-9.8 mm |
| ID3 / ID4 | – | 2.1-3.3 × 3.3-6.3 mm | – | – |

**Cells measured** [M]. Disc phi cells are fixed in angle; their width is quoted at r = 8 cm.

| surface | cell (r-phi × z or r) | cells per 40° | mean clusters per cell | 99.9 % of filled cells at most | clusters lost at K = 2 / 4 / 8 | own cluster inside the 2 × 2 / 3 × 3 cells nearest the OT-only projection |
|---|---|---|---|---|---|---|
| IL1 | 1 × 2 mm | 4,077 | 0.25 | 4 | 2.0 % / 0.07 % / 0 | 59.5 % / 76.5 % |
| IL1 | **2 × 4 mm** | 1,030 | 0.98 | 7 | 14 % / 1.5 % / 0.02 % | 82.9 % / 91.9 % |
| IL1 | 4 × 16 mm | 130 | 7.8 | 25 | 75 % / 53 % / 21 % | 97.9 % / 99.0 % |
| IL2 | **2 × 4 mm** | 2,140 | 0.38 | 5 | 3.5 % / 0.15 % / 0.004 % | 91.6 % / 96.8 % |
| IL3 | **2 × 8 mm** | 1,878 | 0.35 | 5 | 3.2 % / 0.17 % / 0.005 % | 98.6 % / 99.2 % |
| IL4 | **2 × 8 mm** | 2,635 | 0.22 | 4 | 2.0 % / 0.13 % / 0.004 % | 99.1 % / 99.4 % |
| ID1 | **2 × 4 mm** | 1,952 | 0.59 | 8 | 14 % / 2.2 % / 0.05 % | 94.7 % / 97.6 % |
| ID2 | **2 × 4 mm** | 1,952 | 0.64 | 8 | 16 % / 2.8 % / 0.09 % | 96.1 % / 98.1 % |
| ID3 | **2 × 4 mm** | 1,952 | 0.68 | 9 | 17 % / 3.3 % / 0.12 % | 97.1 % / 98.7 % |
| ID4 | **2 × 4 mm** | 1,952 | 0.71 | 9 | 19 % / 3.7 % / 0.15 % | 97.7 % / 99.0 % |

(All six cell sizes per surface: `cluster_flow.json` and `cell_containment.json`.)

- **Outer surfaces (step 1):** a 2 × 2 read of 2 × 8 mm cells (barrel) holds the own cluster as often as the 98 %
  window does (98.6-99.1 % against 98.2-98.4 % [F: `TRAINING_STUDY.md` line 239]); on ID3 and ID4 it takes 3 × 3
  cells of 2 × 4 mm, or 4 × 8 mm cells with K = 16.
- **Inner surfaces (step 2):** 2 × 2 cells of 2 × 4 mm cover at least ±1 × ±2 mm, which matches the narrowed window
  when the track has two outer clusters (61 % of IL1 crossings [F: `TRAINING_STUDY.md` line 986]). With one or no outer cluster the
  window is 9-45 mm long in z: 5 to 24 cells. **The grid does not solve the long forward window on IL1**; small
  cells are needed for the capacity and long reads for the window.
- **The clusters lost are averages over all clusters.** Inside jets, where the tracks of interest are, cells are
  fuller. Not measured.
- Clusters bunch: at a mean of 0.25 per cell, 2 % still fall in cells with more than 2.

**Memory [E].** With the bold cells, K = 8 on IL1 and the discs and 4 on IL2-IL4, and ± 0.05 rad:
- words per event: (1,177 × 8) + (2,446 + 2,147 + 3,012) × 4 + 4 × 2,231 × 8 = 111k words of 72 bits = **8.0 Mb per
  event**, about 7 times the plain list;
- an UltraRAM block is 4,096 words of 72 bits with 2 ports [L]. Each of the 4 × K memories of a surface holds
  several events in flight. Two track pipelines read and the lanes write at the same time: 3 accesses on 2 ports,
  so one copy per pipeline;
- 9 events in flight: IL1 64, IL2 64, IL3 64, IL4 64, each disc 128: **768 blocks (60 % of 1,280)**; 7 events: 480
  (38 %);
- block RAM instead: about 4,100 blocks of 36 kb (512 words of 72 bits each), more than the 2,688 available.
- **A compact alternative:** the clusters as a list sorted by cell, plus a table of start and count per cell (the
  ATLAS Fast Tracker organised hits this way [F: `HARDWARE_ESTIMATE.md` line 386]). About 1.1 Mb per event. It
  costs a sort by cell at ingest (two passes, 108-216 clocks more before the tracks) and 2 more clocks in every
  per-track fetch, which cancels most of the saving of section 3.

**Fetch latency against the existing estimate.**
- Grid: address 1, read 2, window comparison 1 = **3-4 clocks**, the same as assumed [F: `HARDWARE_ESTIMATE.md`
  line 399]. No gain there: the estimate already had it.
- The 15-clock term is the sort of 32 ordered slots of the one-step form [F: lines 430-431]. The rank-then-fit form
  does not sort: its forests do not read the slot position [F: `TRAINING_STUDY.md` line 639]. It keeps the nearest
  8 or 4 of the candidates: 7-9 and 6-7 clocks [F: lines 1108, 1111].
- With the grid the candidates are 4 cells × K = 16 (IL2-IL4) or 32 (IL1, discs). Keeping the nearest 8 of 32 is
  deeper than of 16: on IL1 and the discs the 7-9 clocks may become 9-13 [E].
- **Filling the slots straight from the cells, with no nearest-cluster step** (7 clocks less per step) would need
  K ≤ 2, which loses 2-19 % of the clusters, or 16-32 slots per surface, which multiplies the forests. Not
  attractive.
- The ranker's input "number of clusters in the window" becomes the sum of 4 cell counters, a changed definition
  that needs retraining.

**Writing is the hard part [E].** About 100 clusters per clock go into one shared grid. Two lanes can hit the same
cell in the same clock. If each link serves fixed modules, each lane owns its cells and only module overlaps need
arbitration. If not, a merging stage is needed whose cost I cannot estimate without the link format.

### (f) Pre-sorting inside a cell

- The slots want the nearest clusters to the track's projection. That order depends on the track; no order fixed
  before the track gives it.
- Writing in arrival order already packs a cell (filled places first), which is the only ordering the read needs.
- The useful sort is the sort by cell of the compact alternative in (e).
- **Not worth doing.**

### Resources of the lanes, per processor [E]

- **DSPs:** 0.37 × (4-10) + 0.63 × (8-15) = 6.5-13 multiplications per cluster with alignment and curvature;
  × 118-147 clusters per clock = **770-1,900 DSPs (6-16 %)**. With ideal geometry and shift-and-add rotators on
  the discs: about 0-300. With the direction also as arithmetic: up to 3,400 (28 %).
- **LUTs:** 500-1,500 per lane (decoding, additions, cell address, counters; rough) × 118-147 = **60-220k (3-13 %)**.
  The scoring forests take 9-41 % and LUTs are the scarce resource [F: `TRAINING_STUDY.md` lines 26-37].
- **Block RAM:** module table and x tables about 1.5 blocks per lane, direction table 0.5-7 per lane: 240-1,250
  blocks (9-46 %); the upper end only with 7-bit angles.
- **Latency per cluster:** decode 1-2, module table 2, position 2-16, alignment 3-4 (partly in parallel), cell
  address and counter 3-4, write 1: **12-25 clocks (50-105 ns)**.

## 3. The per-track latency budget, redone

**Conclusion.** About 5 clocks shorter than the existing estimate; 11-29 clocks shorter than a chain that forms the
trained inputs on the track path.

Stages and existing numbers: [F: `TRAINING_STUDY.md` lines 1105-1116 (two steps, top choice), 1251-1253 and line 29
(9 fits); `HARDWARE_ESTIMATE.md` lines 372, 399, 410]. New numbers [E].

| stage | existing estimate | with preprocessing | change | why |
|---|---|---|---|---|
| receive, unpack, cross clock domains | 3-6 | 3-6 | 0 | track side only |
| projection to 8 surfaces | 10-15 | 5-10 | **−5** | no module lookup (2), no local frame (3); global reference radii |
| fetch, outer surfaces | 3-4 | 3-4 | 0 | already assumed a filled cell store |
| differences | 2 | 2 | 0 | radius offset through the multiples formed during the read; +2-3 without that |
| keep the nearest 8 / 4 | 7-9 | 7-9 | 0 | depends on the track; up to +4 on the discs with 32 candidates |
| scoring forests, step 1 | 14-16 | 14-16 | 0 | |
| step-1 fit | about 20 | about 20 | 0 (−1 at most: ladder bit arrives with the cluster) | |
| step 2: projection update | 5-6 | 5-6 | 0 | already a linear update |
| step 2: fetch | 3-4 | 3-4 | 0 | |
| step 2: differences | 2 | 2 | 0 | |
| step 2: keep the nearest | 6-7 | 6-7 | 0 | |
| scoring forests, step 2 | 13-16 | 13-16 | 0 | |
| final fit | about 20 | about 20 | 0 | |
| output | 2-4 | 2-4 | 0 | |
| **total, top choice** | **110-131** | **105-126 (0.44-0.53 µs)** | **−5** | |
| **total, 9 fits** | **123-146** | **118-141 (0.49-0.59 µs)** | **−5** | χ², price and final choice unchanged |

**The same chain without preprocessing of positions and directions** (clusters stored as received, in cells by
module; the trained global-frame differences formed for each fetched candidate): +3 clocks (barrel) to +12 (discs)
after each of the two fetches: **116-155 and 129-170 clocks**, and 2,700-5,400 DSPs for 208 candidates per track in
2 pipelines [E].

**What does not shrink, explicitly.**
- The scoring forests: 27-32 clocks. Their inputs mix track and cluster numbers.
- The two fits: about 40 clocks. The coefficient set is chosen by the track's η and pT and by which surfaces have a
  chosen cluster.
- Keeping the nearest clusters: 13-16 clocks. The order depends on the track.
- The step-2 projection update and both fetches: 11-14 clocks.
- Receive and output: 5-10 clocks.
- Together 96-112 of the 105-126 clocks.

**Aside, not from preprocessing.** The table carries "about 20" clocks for each fit, written for the two-pass fit
[F: lines 1110, 1114]. The broken-line fit is one pass [F: line 1444]. By the hardware document's own count a
one-pass linear step is 10-12 clocks [F: `HARDWARE_ESTIMATE.md` line 533]. If that applies, each fit that becomes
one-pass saves 8-10 clocks, more than all of the preprocessing. I did not change the baseline for this.

## 4. Timing

**Conclusion.** Latency of the preprocessing is not the problem: it needs 12-25 clocks and has hundreds available
unless the clusters arrive later than about 3.4 µs. The arrival time sets the depth of the store instead.

**When it must be finished [E].** Tracks start arriving at about 4.0 µs (given).
- First read of the outer surfaces: 8-16 clocks after the first track (receive 3-6, projection 5-10): 4.03-4.07 µs.
- First read of the inner surfaces: 59-73 clocks after it: about 4.25-4.30 µs.
- So the event's clusters must be completely stored by **about 4.03 µs**.
- With time-multiplexed cluster links an event's clusters take a full 450 ns to arrive. With 15-31 clocks of
  preprocessing (0.06-0.13 µs): **the first cluster must reach the processor by about 3.45 µs, the last by 3.9 µs.**
- Clocks the pipeline may take = (3.58 µs − arrival of the first cluster) × 240 MHz: 500 clocks if the clusters
  start arriving at 1.5 µs, 20 if at 3.5 µs.

**How deep the store must be [E].** An event's clusters are held from their first write to the last track's
step-2 read: 4.0 µs + 104 clocks of track arrival + 73 clocks to the step-2 fetch + 4 = about 4.75 µs.

| first cluster arrives at | held for | events in flight (÷ 0.45 µs, rounded up) | grid memory, both copies |
|---|---|---|---|
| 0.5 µs | 4.25 µs | 10 | 160 Mb |
| 1.5 µs | 3.25 µs | 8 | 128 Mb |
| 2.5 µs | 2.25 µs | 5 | 80 Mb |
| 3.45 µs (latest possible) | 1.3 µs | 3 | 48 Mb |

- The arrival time is not known to me (on-sensor network, readout, fibres, time multiplexing). 1.5 µs is a
  placeholder.
- A later consumer of the same clusters (section 6) adds one event per 0.45 µs.

**18-fold time multiplexing.**
- **Assumption used:** a processor sees only its own time slice's clusters for its sector, one event per 450 ns.
  Then section 1.2 holds. It requires a stage before the processors that sends each crossing's clusters to the
  right one of 18 time slices, with 6,600-13,300 links out of it.
- **The alternative:** a sector's clusters for every crossing go to one place. That is 8.2k clusters every 25 ns,
  1,360-2,130 clusters per clock and 650-1,480 links per sector: not one device. Preprocessing of items (a)-(d)
  would then sit on boards that each serve a fixed part of the detector at 40 MHz, and the grid (e) in the
  time-multiplexed processors behind them.
- **That split is natural in either case** [my reading]: (a)-(d) need only the module's identity, which is known
  where a link from a fixed part of the detector is received, and the decoding by link location must happen there
  anyway. Only (e) must be where the tracks are. The price: the links between the two carry 60-72-bit words
  instead of 33-49.

## 5. What could go wrong or cost more than it saves

1. **The rate.** If the system cannot deliver every cluster to the processors (section 1.3), there is nothing to
   preprocess at this scale. A reduction on the detector changes the occupancies, windows and slot counts as well.
2. **Per-cluster against per-track arithmetic** [E]:

   | multiplications | all clusters, before the tracks | fetched candidates only, on the track path |
   |---|---|---|
   | per sector-event, average load | 9.3k clusters × 6.5-13 = 61-121k | 20.8 tracks × 3.7 surfaces × 4 cells × about 1.5 clusters = 460 clusters: 3-6k |
   | per sector-event, at capacity | 12.8k × 6.5-13 = 83-166k | 208 tracks × 208 candidate places × 6.5-13 = 280-566k |
   | DSPs to provide | 770-1,900 | 2,700-5,400 |

   - On average, on-demand work is 10-40 times less: only 4.8 % of clusters lie in any track's window [F:
     `fisher-condensate/README.md` line 190].
   - A pipelined design is sized for capacity, where preprocessing is 2-4 times cheaper in DSPs and keeps the
     arithmetic off the track path.
   - On-demand wins only in a design sized for the average load, with buffers and truncation.
3. **LUTs, not DSPs.** The lanes take 3-13 % of the LUTs and up to 46 % of the block RAM on the device where the
   forests already take 9-41 %. Moving (a)-(d) to boards upstream avoids that.
4. **Transceivers.** 36-102 cluster links per processor leave little of the 128 for anything else.
5. **Cell capacity is a new truncation**, largest in jets (not measured there).
6. **The long forward window on IL1 for tracks without outer clusters** (15 % of IL1 crossings [F:
   `TRAINING_STUDY.md` line 984]) needs 5-24 cells along z; the grid makes it explicit, it does not remove it.
7. **Retraining.** The radius offset in steps, the cell-defined candidates and the count from cell counters all
   change the inputs slightly. The resolution effect is not measured.
8. **Alignment constants change between runs**; the tables must be reloadable, and a wrong table is a wrong
   position for every cluster of a module.
9. **Writing 100 clusters per clock into one grid** may need a merging stage (section 2 e).
10. **The saving is 5 clocks.** If the per-cluster logic were built for latency alone, it would not pay. It pays
    as the way to have the store and the trained inputs at all.

## 6. The three uses set aside (not studied)

- **A slower, better fit for a late consumer.** The same grid serves it unchanged, read by the same projections.
  It holds each event longer: one more event in flight (16 Mb) per 0.45 µs.
- **Consistency checks between cluster pairs on adjacent layers.** The grid serves the lookup (a cluster's own
  direction gives the cell on the next layer) if the layers' grids share the phi division. But the rate is per
  cluster, about 100 reads per clock instead of 2, so it needs its own copies or an ingest-time neighbour pass.
- **An early vertex from cluster pairs.** The phi division groups the pairs and the z cells give a coarse histogram
  directly. The fine z needs the stored positions, again at the per-cluster rate.

## Measurements

- **Clusters per event, sector, surface, module and cell** [M]: `cluster_flow.py`, cluster table columns `surface`,
  `globalR`, `globalPhi`, `globalZ`, `detId`, `localX`, `localY` of `spstudy_AAAA_fNN_100ev.root` (canon_v5), TTbar
  files 1, 2, 3, 5, 7, 8, 9, 10. **TTbar files 4 and 6 not read; no H→ττ file read.** Reconstruction columns only.
  - 5-event trial first: 0.14 GB. Full run: 23 s, peak 0.66 GB.
  - Barrel cells: uniform in phi (width at the nominal radius) and z. Disc cells: uniform in phi and r, per side.
  - "Clusters lost at K": the share of clusters beyond the K-th in their cell.
- **Own cluster inside the nearest cells** [M]: `cell_containment.py`, on the existing own-cluster residuals of the
  occupancy study (`window_occupancy/own_pairs.npz`, TTbar 1, 2, 3, 5; 288,655 track-surface pairs). The truth match
  is used only to count. The position of the projection inside its cell is averaged over 16 × 16 places. Disc radii
  are taken from the track's |η|. Peak 0.18 GB.
- Free internal disk before each job: 24.0 GB.
- **Not measured:** occupancy of cells inside jets; the effect on resolution of any changed input; step-2
  containment in cells (it needs the step-1 fit; the numbers given are from the narrowed-window widths).

## Sources

**Looked up now:**
- Module counts of the CMS Phase-2 Inner Tracker (3,892; barrel 756, forward 1,728, endcap 1,408) and the module
  links (up to 6 × 1.28 Gb/s): Vertex 2025 talk,
  https://indico.phy.ornl.gov/event/677/contributions/2695/attachments/2132/4729/Andreou_Vertex2025_final.pdf
  (through a search summary, not opened).
- CMS Collaboration, "Alignment of the CMS tracker with LHC and cosmic ray data", arXiv:1403.2286, §4.2 and §5, read
  at https://ar5iv.labs.arxiv.org/html/1403.2286 (first 100,000 characters).
- UltraRAM: 4,096 words of 72 bits, 2 ports; block RAM 36 kb: AMD UG573 and an AMD white paper (through a search
  summary).
- DSP multiplier: 27 × 18 bits, 3 register stages for full speed: AMD UG953 and UG949 (through a search summary).
  The 3 clocks per multiplication are the hardware document's figure.

**Not found or from memory:**
- A formula and a size for the Lorentz-drift shift in the pixel detector (from memory: half the sensor thickness
  times the tangent of the Lorentz angle).
- The radius or phi that defines a track-finder sector, and the sector overlap.
- Any description of a SmartPixels back end.

**Local files read:**
- `/Users/nmangane/smartpixels/doc-archive/br-gbl/HARDWARE_ESTIMATE.md`
- `/Users/nmangane/smartpixels/doc-archive/br-gbl/TRAINING_STUDY.md`,
  `tables_part_b_occupancy.md`
- `/Users/nmangane/smartpixels/doc-archive/track-mvas-unattached-clusters/window_occupancy/README.md`, `tables.md`
- `/Users/nmangane/smartpixels/doc-archive/fisher-condensate/README.md` (section 1), `explained/hardware.md`
- `/Users/nmangane/smartpixels/doc-archive/spix-output-bits/README.md`
- `/Users/nmangane/smartpixels/scratch_local/track_mvas_unattached_clusters/window_occupancy.py`

## Code and data

- `/Users/nmangane/smartpixels/scratch_local/cluster_preprocessing/cluster_flow.py`, `cell_containment.py`
- `/Volumes/WDMac/smartpixels_scratch/cluster_preprocessing/cluster_flow.json`, `cell_containment.json`
  (`cluster_flow_dry.json` is the 5-event trial)
