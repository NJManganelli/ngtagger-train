# Boosted cluster ranking with a broken-line fit for the SmartPixels refit: training study, board budget and final resource tables

**The authoritative algorithm description is `doc-archive/br-gbl/ALGORITHM.md`.**

2026-11-24, 19:12 CST (clock read with `date`; earlier parts written 2026-11-21 23:13 to 2026-11-24 18:44). Python
only; detector scenario AAAA; prompt OT tracks (`L1TTrack`); 200 pileup, study tier; TTbar and H→ττ. **All parts,
follow-ups and the board budget are complete; the final resource tables (directly below) collect the board numbers
by stage, consolidated for the VP1802 and the VU13P side by side at 360 MHz, with outputs to Correlator Layer 1, the
GTT and the GMT (rulings of 2026-11-24).** The present work is the ranking form: boosted decision trees choose the
clusters (Parts C and B) and a fixed-coefficient broken-line fit gives the parameters. **Part A, regressing the track
parameters directly with trees, was the earlier attempt and is abandoned; it is kept for the record.**
**Naming key (2026-11-25, the physicist: "Rename throughout, it's important for posterity").** Every set of cluster
combinations is named by what each surface of a pair may take, with its number of combinations, and always with the
pair it acts on (inner or outer). Earlier text, the frozen plan copies on WDMac and some file and code names still carry the
old handles; this key maps them.

| plain name | combinations | old handles (where they appear) |
|---|---|---|
| inner (or outer) **top** | 1 | "top choice", "top-only", "chain 1" |
| **top on every surface** | 1 | "N = 1" (Parts A, B, C) |
| inner **top or second** | 4 | "inner 2 × 2", "prompt 2 × 2", "the 2 × 2", "the second-best option" (follow-up 1) |
| inner **top or skip** | 4 | "{best, empty}²", "best / empty" (`fu8_best_empty.json`, `DRB_FU5_BE`, key `be`) |
| inner **top, second or skip** | 9 | "inner 3 × 3", "the 3 × 3", "the 3 × 3 choice", "chain 2", "the nine combinations" |
| outer **top or second** / **top or skip** / **top, second or skip** | 4 / 4 / 9 | "outer 2 × 2" / (new) / "outer 3 × 3"; "2 × 2 outer hypotheses" (follow-up 1) |
| inner **top or second, plus the displaced ranker's top** | 5 | "A", "chain A", "2 × 2 + displaced top" |
| inner **top or second, plus the displaced ranker's top or second** | 8 | "B", "chain B", "2 × 2 + displaced 2 × 2"; "displaced 2 × 2" = "the displaced ranker's top or second" |
| inner **top, second or skip, plus the displaced ranker's top** | 10 | "chain 3", "3 × 3 + 1", "3 × 3 + displaced top" |
| inner **top, plus the displaced ranker's top** | 2 | "chain 4", "top + displaced top" |
| **top or second on the 3 (or 4) closest-scored surfaces** | 8 (16) | "N = 8" ("N = 16"), Parts B and C; closest-scored = the surfaces where the two best scores are closest |
| **top, second or skip on the two least certain surfaces** | 9 | "9 combinations with leave-out" / "with the option of no cluster" (Parts B, C): the surface with the lowest top score and, of the others, the one with the closest two scores |
| **true own clusters** | — | "TRUTH-ONLY ceiling" (the combinatorics section) |
| a **pairing** of an outer and an inner option | — | "cell" (the combinatorics section) |

File and code names that still carry an old handle (kept, so that logs and frozen copies keep working):
- **Displaced-ranker follow-up:**
  - `DISPLACED_2X2_PLAN.md`: the plan of inner top or second, plus the displaced ranker's top / top or second;
  - `dranker.py` commands `cand22`, `tune22`, `test22`, `report22`, the runner `run_dr22.sh` and the outputs
    `dr22_AAAA_OT_BRGBL_*`: "22" means top or second;
  - `eval/dr_extra22_*`: inner top or second plus the displaced candidate.
- **Combination keys in stored files:**
  - `fu5_est_*_1full.npz` keys `top`, `x22`, `p100`: inner top, inner top or second, inner top, second or skip at
    price 100;
  - `pcond_combos_*` keys `c00`-`c22` and `cmb_AAAA_OT_BRGBL_*_o<ab>.npz` fit keys `p<ab>`, `d<ab>`: one combination
    each. The first digit is the first surface of the pair and the second the second; 0 = top, 1 = second, 2 = skip.
    The outer combination `o<ab>` reads the same way; `oT` is true own clusters.
- **Code:**
  - `fitc.combos` (top or second on the N closest-scored surfaces), `fitc.combos_skip` (top, second or skip on the two
    least certain surfaces) and `fu3.all_options` (inner top, second or skip);
  - the `partb_results_*.json` keys "N = 1", "N = 8", "9 combinations with leave-out";
  - the `combi.py` command `cells` (the pairings).
- **Model directory:** `models_sep/brgbl_sep_*_inner3x3_*` (`SHARED_NETWORK.md`): networks trained on the tracks of
  inner top, second or skip.

**Newest (2026-11-25, 17:20-17:58 CST): outer slot counts for the 99 % window** (section "Outer slot counts for the
99 % window, with and without the disc pair ranker"; tables in `tables_outer_slots.md`):
- **The rule's counts:** IL3 5, IL4 3, ID3 16, ID4 9; 33 instances against 36 at 8 / 4 / 16 / 8, the same ranking.
- **The disc pair ranker** (nearest 6 × 4 by the rule, or 4 × 4) replaces the disc single scorers and gains 4.5 points
  right on the disc pair, but saves nothing: −0.2 to +2.1 % of a VP1802 per unit.
- **Pooling** the single scorers is not worth it.
- **VP1802 board:** 55-68 % LUTs for 99 % at 8 / 4 / 16 / 8 with the adopted fit.

**Before it (2026-11-25, 15:05-15:55 CST): wider outer windows, a pair ranker, and the region question** (section of that
name; tables in `tables_outer_windows_pair_ranker.md`; the pair ranker's chain step not yet done):
- **A 99 % outer window** with retrained outer forests (slots 8 / 4 / 16 / 8) improves today's 27-fit form by −1.2 ±
  0.3 µm prompt z0 (95 % width −48 µm, prompt d0 −0.2 µm). The declared choice, 99.5 % (slots 16 / 8 / 16 / 8), is
  equal within errors and costs twice the added forest instances.
- **The pair ranker** (nearest 4 × nearest 4 plus singles, shared forest, 24 instances) beats the single scorers on the
  disc pair (right pair 92.7 against 89.1 %). It loses on the barrel (89.8 against 95.4 %, mostly single-surface
  tracks), and it costs about +2-4 clocks. It does not replace the singles overall.
- **Region:** a region input is never used by the forests; the region differences are geometry.
- **The review's crossing findings:** 20-42 % of IL3's "no own cluster" are geometric misses; the disc band 16-16.5 cm
  adds 4-6 % crossings.

**Before it (2026-11-25, 13:55-14:10 CST): where the own cluster ends up on the outer surfaces under today's step 1**
(section of that name; descriptive, tables in `tables_outer_own_cluster.md`):
- **Barrel layers (IL3, IL4):** the own cluster is kept on 91-92 % of crossings. The largest recoverable loss is the
  window (own cluster outside it, 1.5-1.6 %), not the ranking (0.4-0.6 %).
- **Discs (ID3, ID4):** kept on 87-89 %. The ranking order loses 2.5 % and 4.1 %, then the window 1.8 %.
- **The slots and the 0.1 threshold** hardly matter.
- **A pair ranker over top 4 × top 4** could lift ID3 + ID4 from 91.8 % to at most 97.0 %, and IL3 + IL4 by at most
  0.7 points. At |η| 1.2-2.0 most tracks cross only one outer surface.

**Before it (2026-11-25, 09:45-10:30 CST): the outer skip in the final fit only, and which clusters get dropped** (section
"The outer skip in the final fit only, and which clusters get dropped"):
- **Outer "top or skip, never both" in the final fit only × inner "top, second or skip"** (27 final fits; step 1 and
  the inner candidates as today) beats today's pairing beyond 2 paired errors on four columns and is worse on none:
  prompt z0 −1.6 ± 0.2 µm, 95 % width −381 µm, prompt d0 −0.5 µm, displaced d0 −47 ± 19 µm. That is 63 % of the
  step-1-rerun form's prompt z0 gain and all of its 95 % width gain.
- **Its cost:** +3,490 DSPs and +20k LUTs per unit (no extra forests, fetch or store copies). The VU13P keeps 1 unit;
  the VP1802 keeps 3 units only at the lower estimate, else 2, unless about 250 multiplications go into LUTs.
- Outer and inner "top or skip" (16 fits) gains only the 95 % width in the final-fit-only form, at the same DSPs.
- **Which clusters get dropped:**
  - for the prompt gain, IL1, then IL2, at |η| 1.2-2.0, when the top choice is another particle's cluster with the own
    cluster among the slots;
  - for the displaced gain, IL1 and IL2 on tracks produced beyond them;
  - the outer skip adds IL3 (prompt core) and ID3 / ID4 at |η| 1.6-2.4 (tails);
  - IL3 at |η| 1.6-2.0 (the barrel end) is skipped 54 % of the time, mostly own clusters: flagged.
- The drag reading of the section below is confirmed: the inner candidates, not the outer second, go wrong when step
  1 is rerun.

**Before it (2026-11-25, 07:13-10:00 CST): the full matrix of outer × inner options, with "top or skip" and the plain names**
(section "Outer × inner combinatorics, and what the inner "top, second or skip" option catches"):
- **Outer top or skip** (4) × **inner top, second or skip** (9) beats today's pairing (outer top × inner top, second or
  skip) beyond 2 paired errors on every column: prompt z0 −2.5 ± 0.3 µm, 95 % width −370 µm, b/c-daughter d0 −1.1 µm,
  prompt d0 −0.7 µm, displaced d0 −55 ± 20 µm. It recovers most of the loss to perfect outer clusters.
- It needs 4 × the step-2 hardware in the measured form. Keep today's pairing as the buildable baseline; the next
  study is the outer skip in the final fit only.
- Inner top or skip keeps the displaced d0 and the tails of inner top, second or skip, but only 42 % of its prompt z0
  core gain.
- **The section also corrects the two sections below:** their displaced ranker used the regression chain's
  candidates; the effect is within the errors and their verdicts stand.

**Before it (2026-11-24, 23:15-23:46 CST): inner top or second, plus the displaced ranker's top (5) or top or second
(8)** (section "Inner top or second with the displaced ranker"):
- **The pre-declared criterion** (protected columns and a displaced gain against inner top, second or skip) is not met
  on any of 8 lines.
- **On the declared second reading,** inner top or second, plus the displaced ranker's top equals inner top, second or
  skip within errors on all 4 lines, with 5 fits and about 1,400 instead of 2,220 DSPs per unit, for +72k LUTs. Units
  per board do not change.

**Before it (22:16-22:46 CST): a second inner-surface ranker trained on displaced tracks** (section "A second
inner-surface ranker trained on displaced tracks"):
- inner top, plus the displaced ranker's top (2 fits) does not replace inner top, second or skip (TTbar prompt z0
  +2.4-3.3 µm, b/c-daughter d0 +1.2-1.9 µm);
- inner top, second or skip, plus the displaced ranker's top (10) is not met either (TTbar prompt z0 +0.4-0.5 µm);
- as an upgrade of inner top it is met for one line of four (displaced d0 −323 ± 39 µm).

**Before it (21:29-22:05 CST): a leave-out price that depends on how displaced the track looks** (section of that
name): not met for inner top, second or skip (keep price 100); met for inner top's score threshold with 50 trees ×
depth 3, not with 50 trees × depth 4.
**Input-track mismatch, flagged 2026-11-24 22:47 CST.** The track-MVA stage counted in this document's board budget and final tables (stage 11: the clean-track trees and the six-output network; their information numbers, sizes and costs) uses models trained on **seedlessRefit (Kalman refit) tracks**, the `_seedlessRefit` models. The BR-GBL board feeds its track MVAs BR-GBL tracks, so stage 11 does not describe this board. The `_seedlessRefit` numbers stay as the benchmark. The `_BRGBL` models are being trained: the clean-track trees and one joint network with the five widths, the start-radius output and the five parameter corrections, on the recommended chain's tracks. Their numbers will replace stage 11 where it describes the board. Every track MVA now names its input tracks: `_BRGBL`, `_seedlessRefit`, `_OT`, `_OTextended`. The rankers, fits and their resolutions are unaffected.

**Update 2026-11-25 07:10 CST: the `_BRGBL` models are trained** (`track-mvas-unattached-clusters/SHARED_NETWORK.md`, section "Track MVAs_BRGBL"). No single joint network with the 11 outputs passes the pre-declared criterion on test at 8 bits. The six-output network at today's 1,554 multiplications, trained alone on BR-GBL tracks, is worse than the BR-GBL trees. The six outputs of the joint network (1,554) plus a separate 16 × 16 correction network (+1,888; 3,442 multiplications, 2,922 needing a DSP) pass both parts on test, but the validation pick rule does not choose them. Stage 11 stays the `_seedlessRefit` benchmark until the physicist rules which network the board carries.

Labels: **[M]** measured here, **[E]** estimated (arithmetic or the hardware document's formula given). **†** = depends
on the score threshold or the leave-out variant, which were introduced after test-file numbers had been seen (see the
process note in "Part B: what was done").
Companion files: `tables_part_a.md`, `tables_slots_and_reference.md`, `tables_part_c.md`, `tables_part_c_rates.md`,
`tables_part_b.md`, `tables_part_b_occupancy.md`, `figures/`.

## Final resource tables (2026-11-24)

**Notation for forest sizes** (both documents, from 2026-11-24): in words the first time, e.g. "50 trees of depth 3";
after that always trees first, then depth: "50 trees × depth 3". The clean-track forests are 100 trees of depth 3
or 100 trees of depth 4 per window ("100 trees × depth 3", "100 trees × depth 4").

**Consolidated version (the physicist's rulings of 2026-11-24, latest): the VP1802 and the VU13P side by side,
360 MHz from input to output on both, outputs to Correlator Layer 1 (CL1), the GTT and the GMT.** The earlier
versions follow below it as recorded studies: the 240 MHz tables with one output destination; the I/O version with
outputs to CL1 and the GTT; the three-fills study. Labels: **[M]** measured in this study; **[given]** by the
physicist or by the shared-network study; **[looked up]** with source; **[E]** estimated (arithmetic or rough).

**Rulings applied:**
- every track is processed (104 per link is the limit); latency fixed, no queues;
- broken-line fit in both steps; slots 8 / 4 / 8 / 4; score threshold 0.1 and price 100 (†);
- the inner fit is the top choice or the inner top, second or skip (9 combinations). The inner top or second has no "empty"
  option and is not a selection;
- clean-track MVA as trees; start-radius MVA as a distilled output of the shared network; |d0| beside the d0
  variance;
- raw cluster buffer; both eta sectors of a nonant share one cluster store;
- 4 track input links per Apollo; the SmartPixels board feeds CL1, the GTT and the GMT (the Apollo keeps no track
  output link);
- **both devices**, 360 MHz throughout;
- link rates as in the link table below: on the VP1802 by the rate ruling; on the VU13P every link at 25 Gb/s,
  since its transceivers do not do PAM4.
- **The output word size per destination is a parameter.** The output-format study (`OUTPUT_FORMAT.md`, another
  agent) will set it. The 256-bit word is carried as the baseline because it is the one the physicist allocated
  earlier.

(Correction: a first draft of this part, written 2026-11-24 18:33, was on the VP1802 only, from a misread ruling;
the VU13P is restored here.)

### Output links: what each version counted, and what "6 links" means

**The Apollo's own format** [given]: per destination **2 links, one per eta sector, each carrying 104 tracks of 96
bits**; 6 links in total for its three destinations (GTT, GMT, CL1).

**Where this study's "6" comes from:** one destination receiving **208 tracks of 256 bits** (the 256-bit output word
the physicist allocated earlier) = 53,248 bits per 450 ns, against 9,984 payload bits per 25 Gb/s link (156 words of
64 bits) = 5.3, so **6 links per destination**. That it equals the Apollo's 6 is a coincidence of the numbers: the
Apollo's 6 are 2 links for each of 3 destinations at 96 bits; this study's 6 are for one destination at 256 bits.

| version (where it stands in this document) | destinations counted | output links per unit at 25 Gb/s | at 56 / 112 Gb/s | track input links per unit |
|---|---|---|---|---|
| first board budget, 2026-11-22 (item 5 of "Board budget and time slices") | one | 4 (given at the time; 4 links carry 156 tracks of 256 bits, 208 need 6) | (25 Gb/s class only) | 2 |
| revision of 2026-11-24 (VP1802 board with 120 links) | one | 6 (4 for 156 tracks) | 3 / 2, at the clusters' line rate | 2 |
| final tables before the I/O ruling (recorded below) | one | 6 (stage 12) | 3 / 2 | 2 |
| three-fills study (recorded below) | one per unit | 6 in fill (i); 4 in fills (ii) and (iii), which assumed the 128-bit format (156 tracks) | 3 / 2 in fill (i); 2 / 1 in (ii) and (iii) | 2 |
| I/O ruling with outputs to CL1 and the GTT (recorded below) | two: CL1, GTT | 12 (6 + 6) | 6 / 4, at the clusters' line rate | 4 |
| **this version** | **three: CL1, GTT, GMT** | **VP1802: CL1 and GTT 6 + 6; VU13P: 6 + 6 + 6** | **VP1802: GMT 3 at 56 or 2 at 112** | 4 |

- **Each version counted each of its destinations once; nothing was counted twice.** The one-destination versions
  predate the ruling that the board feeds more than one destination; against the present ruling they lack the
  second and third sets. The first version's 4 links were 2 short of 208 tracks of 256 bits.
- Correction to the three-fills study: its note said its board counts assumed "no output budget"; its link counts
  did include one output set per unit (table above). The note is corrected in place.

**Output links per destination** [E] (208 tracks per nonant and time slice; payload per 450 ns: 9,984 bits per
25 Gb/s link, scaled by the line rate). First number: both eta sectors packed into one stream; in brackets: each
link carries one eta sector only (as the Apollo's links do):

| output word | bits per destination per 450 ns | 25 Gb/s | 56 Gb/s | 112 Gb/s |
|---|---|---|---|---|
| 96 bits | 19,968 | 2 (2) | 1 (2) | 1 (2) |
| 128 bits | 26,624 | 3 (4) | 2 (2) | 1 (2) |
| 192 bits | 39,936 | 4 (4) | 2 (2) | 1 (2) |
| 256 bits | 53,248 | 6 (6) | 3 (4) | 2 (2) |

Totals for the three destinations (examples; **the word size per destination is a parameter, not chosen here**).
VP1802: CL1 and GTT on 25 Gb/s, GMT on 56 / 112 Gb/s; VU13P: all three on 25 Gb/s:

| case | output links per unit, VP1802 | VU13P |
|---|---|---|
| **all at 256 bits (the baseline carried below)** | **14-15 (14-16)**: 6 + 6 + 3 or 2 | **18 (18)** |
| CL1 256 bits; GTT and GMT 128 bits | 10-11 (12) | 12 (14) |
| CL1 256 bits; GTT and GMT 96 bits | 9 (10) | 10 (10) |
| all at 96 bits (the Apollo's word) | 5 (6) | 6 (6) |

### The devices and the link rates

| | LUTs (70 %) | flip-flops | block RAM (36 kb) | UltraRAM (288 kb) | DSPs | SLRs | links |
|---|---|---|---|---|---|---|---|
| **VP1802** [vendor figures given by the physicist] | 3,360,896 (2.35M) | 6,721,792 | 4,941 | 2,549 | 14,352 DSP58 | 4 | board: 120 (30 QSFP), each 25 Gb/s NRZ or 56 / 112 Gb/s PAM4 |
| **VU13P** [vendor figures given by the physicist; also DS890 via HE] | 1,728,000 (1.21M) | 3,456,000 | 2,688 | 1,280 | 12,288 DSP48E2 | 4 | 128 GTY, up to 32.75 Gb/s NRZ, no PAM4 |

- **The VU13P's 128 is its own per-device count** in the vendor's product table [looked up via HE: DS890], and also
  the highest in the family. How many a given board and package bring out was not checked.
- **By ruling, the VP1802 stands in, conservatively, for a board one or two generations newer.**
- Per SLR (a quarter of the device): VP1802 840k LUTs, 3,588 DSPs, 1,235 block RAM, 637 UltraRAM; VU13P 432k, 3,072,
  672, 320.
- Flip-flops never bind (trees use about 0.45 per LUT; both devices have 2 per LUT).
- **DSP packing for the network:** DSP58 three-element 8-bit dot product (÷ 2.5-3) on the VP1802; DSP48E2 two INT8
  products per DSP, about ÷ 1.75 in practice, on the VU13P (sources in the notes to the recorded 240 MHz table).

| link | VP1802: rate, links per unit | VU13P: rate, links per unit | content |
|---|---|---|---|
| clusters in | 112 Gb/s only: **9 / 12** | 25 Gb/s: **39 / 52** (upper case 32.75 Gb/s: 30 / 40) | 12,000 / 16,000 clusters of 32 bits per 450 ns |
| tracks in, from the Apollo | 25 Gb/s: **4** | 25 Gb/s: **4** | 2 per eta sector; 104 tracks of up to 192 bits per eta sector, i.e. 52 tracks of 3 words per link: exactly the 156 words of the packet |
| out to CL1 | 25 Gb/s: 6 at 256 bits (2-6 over the word sizes) | 25 Gb/s: 6 (2-6) | 208 tracks per nonant and time slice |
| out to the GTT | 25 Gb/s: 6 (2-6) | 25 Gb/s: 6 (2-6) | the same |
| out to the GMT | 56 or 112 Gb/s: 3 or 2 (1-4) | 25 Gb/s: 6 (2-6) | the same |
| **total per unit** | **27-29 / 30-32 at 256 bits**; 18-28 over the word sizes | **61 / 74 at 256 bits**; 49-61 / 62-74 over the word sizes; 40-52 / 50-62 with 32.75 Gb/s cluster links | |

- **On the VU13P I use 25 Gb/s for every link as the main case**, and 32.75 Gb/s for the cluster links as the
  upper case. The track inputs and the outputs stay at 25 Gb/s, because their far ends (the Apollo, CL1, the GTT and
  the GMT) are given at 25 Gb/s.
- The physicist wrote "54 or 114G" for the GMT link of the VP1802; I read it as the board's 56 and 112 Gb/s PAM4
  rates. The GMT board uses the same VP1802.
- **Assumption to flag:** the GMT receives the same 208 tracks as CL1 and the GTT; its word size is a parameter.
- Line-rate scaling is linear. At 112 Gb/s that gives 44,728 payload bits per 450 ns, about 99 Gb/s, close to the
  usual 100 Gb/s of payload per 112 Gb/s lane after forward error correction [from general experience, not looked
  up].
- **Not assumed:** the GMT links freed on the Apollo would allow 6 track input links per Apollo (3 per eta sector,
  up to 288 bits per track) if a wider track word is ever wanted. That would add 2 links per unit.
- **A check on the VP1802's 112 Gb/s count:** the vendor's "140 (70)" GTM entry reads as 140 lanes up to 58 Gb/s or
  70 channels at 112 Gb/s [E: my reading]. Four units need 36-56 links at 112 Gb/s, within the 70. If each takes
  two lanes, they occupy 72-112 of the 140 GTM lanes, and 8-36 of the 64 links at 25 Gb/s would have to sit on GTYP
  transceivers (count not read). The board's lane map decides; the 120 links are taken as given.

### Clocks at 360 MHz: what was scaled, and how (both devices)

- **Every track-path clock count of the earlier tables was a 240 MHz figure**: mine (estimated), and the
  shared-network study's clean-tree (12 and 13) and network (33-46) counts, given at 240 MHz. **Each is multiplied by
  1.5 and rounded up**, which keeps each stage's time in ns. That is the conservative reading: a stage needs more
  register levels at the faster clock.
- **Optimistic bound:** if the 240 MHz designs close at 360 MHz unchanged, the counts stay the same and every
  latency is two thirds of the figure given (last column of the latency table).
- The same scaling applies on both devices. For scale, the track finder's Kalman filter closes at 360 MHz on a VU13P
  [looked up earlier: Schuh, slide 19].
- The cluster-side counts are scaled the same way (preprocessing 18-38 clocks per cluster from 12-25; the sort
  162-324 per event from 108-216). They stay off the track path: the unpacking starts 2-3 periods (0.9-1.4 µs)
  before the event's tracks.
- **Cluster lanes:** at 360 MHz the same cluster rate needs two thirds as many lanes (79-98 instead of 118-147 at the
  99.9 % point), so the preprocessing LUTs, block RAM and DSPs are scaled by 2/3. The unpack, buffer and sort LUTs
  are not scaled (conservative).
- **Raw buffer at 360 MHz**, two clusters per 72-bit word:
  - a 112 Gb/s lane (VP1802) delivers 8.6 clusters, 4.3 UltraRAM words, per clock: 5 blocks, 45-60 per unit;
  - a 25 Gb/s lane (VU13P) delivers 1.9 clusters, 0.96 words, per clock: 1 block, 39-52 per unit;
  - a 32.75 Gb/s lane delivers 1.26 words per clock: 2 blocks, 60-80 per unit.
- Stage 1a loses its 360 → 240 MHz crossing; its clocks are not reduced for that (conservative).
- **Not checked:** whether the forests, the fits and the network close timing at 360 MHz on either device. This is
  the first place-and-route test.

### Stages per unit at 360 MHz (both devices)

**Unit** = one nonant in one time slice = both eta sectors = 2 per-track pipelines. Each pipeline is two-thirds used
at 360 MHz; the interleave below lets pipelines serve two units. Classes:
- **A:** once per event;
- **B:** per cluster stream;
- **C:** per track. The C rows are for the unit's 2 pipelines; one pipeline is half. The coefficient UltraRAM of
  stage 10 is per pair of pipelines (dual-port).

Percentages are of the VP1802 / of the VU13P. Bold: the alternative in the recommended selection.

| stage | alternative | LUTs (% VP1802 / VU13P) | block RAM | UltraRAM | DSPs | links per unit | clocks at 360 MHz (240 MHz count) | class | label |
|---|---|---|---|---|---|---|---|---|---|
| 1a. track link receive and unpack (no clock crossing) | 4 links; 104 tracks of up to 192 bits per eta sector | 4k (0.1 / 0.2 %) | – | – | 0 | 4 at 25 Gb/s | 6-12 (4-8, with the 192-bit unpack) | per unit | E rough |
| 1b. cluster link receive and unpack | 12,000 / 16,000 clusters of 32 bits | 40-55k (1.2-1.6 / 2.3-3.2 %) | – | – | 0 | VP1802 9 / 12 at 112 Gb/s; VU13P 39 / 52 at 25 Gb/s | off the track path | B | E |
| 2. raw cluster buffer (32 bits, up to 4 µs, a FIFO per lane) | | 5k (0.1 / 0.3 %) | – | VP1802 45-60 (1.8-2.4 %); VU13P 39-52 (3.0-4.1 %) | 0 | | off the track path | B | E |
| 3. cluster preprocessing, 79-98 lanes | **tables** | 40-147k (1.2-4.4 / 2.3-8.5 %) | 160-830 (3.2-17 / 6.0-31 %) | – | 0-200 (0-1.4 / 0-1.6 %) | | 18-38 per cluster (12-25), off the track path | B | F: `CLUSTER_PREPROCESSING.md`, × 2/3 |
| | arithmetic | 40-147k (1.2-4.4 / 2.3-8.5 %) | 120-147 (2.4-3.0 / 4.5-5.5 %) | – | 510-1,270 (3.6-8.8 / 4.2-10 %) | | the same | B | F, × 2/3 |
| 4. sort into the store (sorted list + start-and-count per cell; 72-bit form held for 4-5 events) | | 20-40k (0.6-1.2 / 1.2-2.3 %) | – | 31-38 (1.2-1.5 / 2.4-3.0 %) | 0 | | sort 162-324 per event (108-216), before the tracks | A: busy at least one period, so one sorter per unit | E |
| 5. step-1 projection (8 surfaces), fetch, differences, keep the nearest 8 / 4 | | 60k (1.8 / 3.5 %) | – | – | 160 (1.1 / 1.3 %) | | 29-41 (19-27) | C | E |
| 6. ranking round 1 (outer surfaces, 24 forests per pipeline; high cost per node) | 20 trees of depth 3 | 80k (2.4 / 4.6 %) | – | – | 0 | | 17-21 (11-14) | C | M nodes, E LUTs |
| | **50 trees × depth 3** | 190k (5.7 / 11 %) | – | – | 0 | | 20-23 (13-15) | C | M, E |
| | 50 trees of depth 4 | 351k (10 / 20 %) | – | – | 0 | | 21-24 (14-16) | C | M, E |
| 7. first-stage fit (broken-line, OT seed + up to 2 outer clusters, one pass) | | 2k (0.1 / 0.1 %) | 10 (0.2 / 0.4 %) | – | 40 (0.3 / 0.3 %) | | 15-18 (10-12) | C | E |
| 8. step-2 projection update, fetch, differences, keep the nearest 8 / 4 | | 60k (1.8 / 3.5 %) | – | – | 80 (0.6 / 0.7 %) | | 27-32 (18-21) | C | E |
| 9. ranking round 2 (inner surfaces, 24 forests per pipeline) | 20 trees × depth 3 | 80k (2.4 / 4.6 %) | – | – | 0 | | 17-21 (11-14) | C | M, E |
| | **50 trees × depth 3** | 196k (5.8 / 11 %) | – | – | 0 | | 20-23 (13-15) | C | M, E |
| | 50 trees × depth 4 | 381k (11 / 22 %) | – | – | 0 | | 21-24 (14-16) | C | M, E |
| 10. final fit (broken-line, one pass) and choice | top choice | 5k (0.1 / 0.3 %) | – | 40 (1.6 / 3.1 %) | 160 (1.1 / 1.3 %) | | 15-18 (10-12) | C | E |
| | **inner top, second or skip (9 combinations)** | 10k (0.3 / 0.6 %) | – | 110 (4.3 / 8.6 %) | 2,220 (15 / 18 %) | | 33-41 (22-27) | C | E |
| 11a. track MVAs: clean-track trees, two copies (in parallel with 11b, so the stage latency is the network's) | **100 trees × depth 3 per window** | 33k (1.0 / 1.9 %) | – | – | 0 | | 18 (12), in parallel | C | given |
| | 100 trees × depth 4 per window (+0.0013 nats prompt, +0.0076 displaced; no gain at the 10 % working point) | 69k (2.1 / 4.0 %) | – | – | 0 | | 20 (13), in parallel | C | given |
| 11b. track MVAs: network (six outputs, distilled; 1,554 multiplications per track, 8 bits) | **packed** (VP1802 ÷ 2.5-3; VU13P ÷ 1.75) | 65k (1.9 / 3.8 %) | – | – | VP1802 861-1,033 (6.0-7.2 %); VU13P 1,476 (12 %) | | 50-69 (33-46) | C | given; packing E from the looked-up DSP modes |
| | not packed | 65k (1.9 / 3.8 %) | – | – | 2,583 (18 / 21 %) | | 50-69 (33-46) | C | given |
| 12. output formatting and transmit, to CL1, the GTT and the GMT | 256-bit words (a parameter) | 20k (0.6 / 1.2 %) | – | – | 0 | VP1802 6 + 6 at 25 Gb/s, GMT 3 at 56 or 2 at 112; VU13P 6 + 6 + 6 at 25 Gb/s (other words: tables above) | 3-6 (2-4) | per unit | E rough: 10k as before, +5k per further destination |
| interleave (only where a pipeline serves two units) | per such pipeline | +5k (0.1 / 0.3 %) | – | – | 0 | | +3: phase alignment 0-2, slot multiplexer 1 | C | E rough |

- Packing applies only to the network (8-bit weights × 8-bit activations). It cannot be used for the fits, the χ²,
  the projections or the arithmetic preprocessing (16-27-bit operands); the rankers use no DSPs. The fits'
  DSP counts are taken as equal on both devices (the DSP58's wider multiplier is not used to lower them).
- Dropped from this table (kept in the recorded 240 MHz table): the 35-tree rankers and 20 trees of depth 4; the
  low-cost per-node case; the inner top or second; the grid stores; the all-in-one network and the all-trees track MVAs.
- **Correction against the earlier totals:** the recorded per-slice totals of the recommended and best-resolution
  selections took the top-choice fit's 5k LUTs instead of the inner top, second or skip's 10k (5k per unit too low). Corrected here.

### The interleave at 360 MHz (fixed latency, no queue; both devices)

Each eta-sector stream delivers 2 tracks per 3 clocks (one per 3 clocks on each of its 2 links); a pipeline takes
one track per clock. Every link gets a fixed (pipeline, slot) in a pattern that repeats every 3 clocks:

| units on the board | streams | tracks per clock | pipelines, each unit its own | pipelines, interleaved | slots used | sharing |
|---|---|---|---|---|---|---|
| 1 | 2 | 1.33 | 2 | 2 (no saving) | 4 of 6 | none |
| 2 | 4 | 2.67 | 4 | **3** | 8 of 9 | 1 pipeline serves both units |
| 3 | 6 | 4.00 | 6 | **4** | 12 of 12 | 2 pipelines each serve two units |
| 4 | 8 | 5.33 | 8 | **6** (as two pairs) | 16 of 18 | 2 pipelines each serve two units |

- **Every unit is served by exactly 2 pipelines**, as without the interleave, so each unit's store keeps its 2
  readable copies (store UltraRAM unchanged). A pipeline serving two units reads a copy of each, chosen by slot (the
  +5k LUTs above). The coefficient tables are the same for every unit: one copy per pair of pipelines.
- **Its price:** a pipeline serving two units must sit next to both units' stores; otherwise the fetched candidates
  cross between SLRs. That is a place-and-route question; I give no number.
- The 6-word gap of each packet leaves idle slots; all assignments are fixed, so the latency is fixed per link.

### Units per board, boards in the system, and what binds

Ranges: lower / upper estimates, taken together (cluster lanes 40-147k LUTs; preprocessing block RAM and DSPs;
network packing). LUTs to 70 % of the device, everything else to 100 %. Links: 120 per VP1802 board, 128 per VU13P.
162 units in the system (9 nonants × 18 time slices); boards = 162 / units per board, rounded up.

**Per unit** (2 pipelines; 256-bit outputs; links for 12,000 / 16,000 clusters):

| selection | LUTs (% VP1802 / VU13P) | DSPs, VP1802 / VU13P | block RAM | UltraRAM, VP1802 / VU13P | links, VP1802 / VU13P | TTbar test: b/c d0 / prompt z0 / displaced d0 [M] |
|---|---|---|---|---|---|---|
| **lean:** 20 trees × depth 3 ranker, top choice, table preprocessing, packed network | 514-656k (15-20 / 30-38 %) | 1,301-1,673 / 1,916-2,116 | 168-843 | 116-138 / 110-130 | 27-29 / 30-32; 61 / 74 | 25.1 / 98.5 / 958 µm |
| **recommended:** 50 trees × depth 3, inner top, second or skip, table preprocessing, packed network | 745-887k (22-26 / 43-51 %) | 3,361-3,733 / 3,976-4,176 | 168-843 | 186-208 / 180-200 | the same | 21.8 / 91.8 / 503 µm (measured with the regression-fitted step 1; the broken-line step 1 is equal within errors for 50 trees × depth 4 and 20 trees × depth 3) |
| **best resolution:** 50 trees × depth 4, inner top, second or skip, arithmetic preprocessing, network not packed | 1,091-1,233k (32-37 / 63-71 %) | 5,596-6,350 on both | 130-157 | 186-208 / 180-200 | the same | 21.5 / 91.0 / 468 µm |
| seedlessRefit | | | | | | 19.8 / 89.4 / 365 µm |

**Units per board** (links: 12,000 / 16,000 clusters; "words": over the output word sizes of the tables above):

| device | selection | links allow | each unit its own pipelines (LUTs, DSPs) | interleaved (LUTs, DSPs) | **units per board** | binds | **boards** |
|---|---|---|---|---|---|---|---|
| VP1802 | lean | 4 / 3-4 at 256 bits; 4-6 / 4-5 over the words | 3-4: 4 units 61-78 %, 36-47 % | 4 units on 6 pipelines: 50-67 %, 27-36 %; 5 units (7) 60-81 %; 6 units (8) 69-95 % | **4** at 256 bits (3 at 16,000 clusters with the GMT at 56 Gb/s); **4-6** with shorter words (5-6 only at the lower estimates) | links at 256 bits; LUTs with shorter words | **41** (27-54) |
| VP1802 | **recommended** | the same | 2-3: 3 units 67-79 %, 70-78 % | **3 units on 4 pipelines: 48-61 %, 47-53 %**; 4 units (6) would need 71-88 %, 70-79 % | **3** | LUTs | **54** |
| VP1802 | best resolution | the same | 1-2: 2 units 65-73 %, 78-88 % | 2 units on 3 pipelines: 51-59 %, 60-71 %; 3 units (4) 69-82 %, 82-97 % | **2** (3 at the lower estimates) | LUTs, then DSPs | **81** (54) |
| VU13P | lean | 2 / 1 at 25 Gb/s (2 / 2 only with all-96-bit words); with 32.75 Gb/s cluster links 2 / 2 (3 / 2 with all-96-bit words) | 1-2: 2 units 59-76 %, 31-34 % | **2 units on 3 pipelines: 49-65 %, 23-27 %**; 3 units (4) 68-92 % | **2** (1 at 16,000 clusters on 25 Gb/s cluster links unless all words are 96 bits; 3 only with 32.75 Gb/s cluster links, all-96-bit words, 12,000 clusters and the lower estimates) | links, then LUTs | **81** (54-162) |
| VU13P | **recommended** | the same | 1: 43-51 %, 32-34 % | 2 units on 3 pipelines: 69-85 %, 49-52 % (fits only at the lower estimates) | **1** (2 at the lower estimates, interleaved) | LUTs | **162** (81) |
| VU13P | best resolution | the same | 1: 63-71 %, 46-52 % (the upper end 1.4 points over the 70 % guide) | 2 units on 3 pipelines: 99-115 %: no | **1** (marginal at the upper estimate) | LUTs | **162** |

- **Block RAM** never binds: at most 68 % (VP1802, lean, 4 units, 7-bit-angle tables) and 63 % (VU13P, lean,
  2 units). **UltraRAM** never binds: at most 28 % and 31 %.
- **What the output word size changes:** only the lean selection's units per board. On the VP1802 it takes the lean
  selection from 4 to up to 6; on the VU13P it decides between 1 and 2 at 16,000 clusters. The other selections are
  bound by logic whatever the word.
- **SLRs** (a quarter of the device each; transceivers assumed spread evenly, 30 per SLR on the VP1802 board and 32
  on the VU13P, since the quad placement was not found):
  - VP1802, lean, 4 units: one unit per SLR works with own pipelines only at the lower estimates (61-78 % of an
    SLR's LUTs); interleaved, two units with 3 pipelines per pair of SLRs (50-67 %);
  - VP1802, recommended: 3 units with 4 pipelines over 4 SLRs (48-61 %); the units and the two shared pipelines
    straddle SLR boundaries;
  - VP1802, best resolution: 2 units with 3 pipelines over 4 SLRs (51-59 %);
  - VU13P, lean: 2 units with 3 pipelines over 4 SLRs (49-65 %);
  - VU13P, recommended: one unit over 3 SLRs (57-68 %) or 4 (43-51 %);
  - VU13P, best resolution: one unit over all 4 SLRs (63-71 %).
- **Against the recorded 240 MHz I/O version:**
  - VP1802: recommended 3 units, 54 boards (unchanged; that version needed the 360 MHz interleave too); best
    resolution 2, 81 boards (unchanged); lean 4, 41 boards.
  - VU13P: lean 2 (was 1-2), recommended 1 (unchanged), best resolution 1 (was 0-1).
  - The VP1802's per-unit links fall from 55-68 at 25 Gb/s to 27-32, because the clusters are on 112 Gb/s; the
    VU13P's rise to 61 / 74 with the third output destination.

### The final-fit alternatives, measured [M] (unchanged; valid for every version)

Broken-line chain; TTbar test (H→ττ in brackets); inner variants at price 100 (†); core width ± error, µm:

| ranker | final fit | b/c-daughter d0 | prompt z0 (95 % width) | displaced d0 | own IL1 cluster kept | wrong IL1 offers left out | own IL1 top choices dropped | DSPs per unit [E] |
|---|---|---|---|---|---|---|---|---|
| — | seedlessRefit | 19.8 ± 0.7 | 89.4 ± 1.1 (1502) [92.0] | 365 ± 49 [741] | 0.924 | | | |
| 50 trees × depth 4 | top choice | 22.8 ± 1.3 | 92.8 ± 1.1 (1335) [94.8] | 756 ± 77 [1151] | 0.941 | 0 | 0 | 160 |
| 50 trees × depth 4 | inner top or second | 22.1 ± 1.2 | 90.8 ± 1.0 (982) [93.2] | 708 ± 75 [1149] | 0.944 | 0 | 0 | 696 |
| 50 trees × depth 4 | **inner top, second or skip** | 21.5 ± 1.0 | 91.0 ± 1.0 (1041) [93.7] | 468 ± 49 [800] | 0.935 | 34 % | 1.0 % | 2,220 |
| 20 trees × depth 3 | top choice | 25.1 ± 1.5 | 98.5 ± 1.3 (3167) [100.9] | 958 ± 85 [1477] | 0.926 | 0 | 0 | 160 |
| 20 trees × depth 3 | inner top or second | 23.8 ± 1.3 | 94.7 ± 1.2 (1999) [95.4] | 898 ± 75 [1362] | 0.933 | 0 | 0 | 696 |
| 20 trees × depth 3 | inner top, second or skip | 22.3 ± 1.1 | 94.5 ± 1.2 (1812) [96.6] | 542 ± 56 [892] | 0.921 | 47 % | 1.3 % | 2,220 |

- Inner top or skip (4 combinations) was measured (50 trees × depth 4: 21.9 / 92.4 / 470 µm; 20 trees × depth 3: 23.4 / 96.3 / 529 µm;
  `eval/fu8_best_empty.json`) and is **dropped by the physicist's ruling**: the inner layers take the top choice or the
  inner top, second or skip only.

### Latency (board only) into CL1, the GTT and the GMT (both devices)

The three outputs leave the same formatter in parallel, and both devices run the same stages at 360 MHz, so the
board latency is the same for all three destinations and for both devices [E]:

| selection | clocks at 360 MHz (each stage × 1.5) | ns | interleaved (+3 clocks) | optimistic bound: the 240 MHz counts kept at 360 MHz |
|---|---|---|---|---|
| lean | 179-238 | 497-661 | 506-669 | 328-439 ns |
| recommended | 203-265 | 564-736 | **572-744** | 372-486 ns |
| best resolution | 205-267 | 569-742 | 578-750 | 378-492 ns |

- **Link latency is not included.** For one input and one output hop at 25 Gb/s NRZ (serialisers and fibre) it is
  about 0.1-0.25 µs: **an unsourced estimate** from general experience, not looked up. On the VP1802 the GMT link
  at 56 or 112 Gb/s PAM4 normally runs with forward error correction, which adds link latency beyond that estimate
  (also unsourced; not estimated). On the VU13P every link is 25 Gb/s NRZ.
- **End to end into CL1 and the GTT**, recommended selection: about 0.56-0.74 µs on the board (0.57-0.74 µs
  interleaved) plus the unsourced link estimate, i.e. about 0.7-1.0 µs, inside the ~1.2 µs gap the physicist named.
  No gap was given for the GMT.
- 360 MHz does not shorten the latency in the conservative reading (the stages keep their time in ns); it buys the
  interleave, i.e. fewer pipelines per unit.

### The fit stage like for like: fixed coefficients, a per-track broken-line solve, and the Kalman refit

**The question (the physicist, 2026-11-24):** what would a per-track solve cost in latency and DSPs, what is the
equivalent Kalman cost, and is the broken-line fit cheap only because it takes a shortcut whose cost against the
true fit is not yet known?

**Comparison basis.** Fit stage only; the same inputs (the OT seed with its covariance, plus the chosen clusters on up
to 8 surfaces); one track per clock per pipeline at 360 MHz; DSPs per pipeline (a unit has 2).

**Assumptions for the solve** [E]:
- **System:** the General Broken Lines form (Kleinwort, arXiv:1201.4320 [looked up]): one q/p correction plus 2
  offsets per point, so **17 unknowns for 8 points**. It is a bordered band matrix with band width m = 5 and border
  b = 1 (§1, §3), solved by root-free Cholesky (LDLᵀ). The solution costs O(n_par (m + 1)²) operations, linear in
  the number of points (§2.2, §4.2). The OT seed enters as an external 5 × 5 precision at the reference point. Its
  diagonal covariance needs 5 reciprocals; the 7 step lengths need 7 more.
- **Building the normal equations** per track: per point the measurement projection and its weight (about 24
  multiplications); per kink (6 inner points) the kink Jacobian from the step lengths and its contribution to the
  7 × 7 block (about 60 with diagonal 2 × 2 blocks, about 180 with general ones); the seed term (about 200). In all
  about **800-1,500**.
- **Dense LDLᵀ of 17 × 17:** about 820 multiply-adds for the factor, plus about 140 scalings, about 290 for the
  substitutions: **about 1,250**.
- **Banded LDLᵀ (m = 5, b = 1):** per pivot 15 trailing updates, 5 scalings and 6 border updates; with the
  substitutions **about 650** (the paper's 17 × 6² ≈ 610).
- **DSPs:** one DSP58 per product; on the VU13P about 1.5 DSP48E2 per product, because the normal-matrix entries need
  wider operands than 27 × 18. Each reciprocal is a block-RAM seed plus one Newton-Raphson step: 2-3 DSPs, about
  10 clocks on DSP58 and 12 on DSP48E2 (a two-DSP cascade at 24 bits). A LUT-only iterative divider takes 20-26
  clocks instead. One dependent DSP step is 4 clocks at 360 MHz.
- **Latency is set by the pivot chain, not by the multiplications.** Each of the 17 pivots needs the previous one's
  reciprocal and one or two dependent multiply-subtracts: 14-18 clocks per pivot on DSP58, 16-20 on DSP48E2, 24-34
  with a LUT divider. The banded form has the same chain as the dense one; it saves multiplications, not time.
- The rest of the latency: the build, 22-26 clocks; the border (q/p) solve, the back substitution of the reference
  point and the conversion to the five track parameters, 34-42 clocks (36-44 on DSP48E2).
- **Best case:** if the two offset directions decouple (diagonal transformation matrices, m = 4; Kleinwort §3), the
  two chains of 8 pivots run in parallel and meet at the border.

| fit stage | multiplications per track | sequential reciprocals | DSPs per pipeline, VP1802 / VU13P | latency at 360 MHz | label |
|---|---|---|---|---|---|
| **fixed broken-line coefficients, top choice (as built)** | 80 (5 parameters × up to 16 coordinates; the coefficients are a table read) | 0 | 80 / 80 | 15-18 clocks, 42-50 ns | E (stage 10) |
| fixed broken-line coefficients, inner top, second or skip (as built: 9 fits and their χ²) | about 1,110 | 0 | 1,110 / 1,110 | 33-41 clocks, 92-114 ns | E (stage 10) |
| **per-track broken-line solve, dense LDLᵀ (17 × 17)** | 2,000-2,800 | 17 (+12 in parallel) | about 2,100-2,900 / 3,100-4,300 | 294-374 clocks, 0.82-1.04 µs (DSP58); 332-412, 0.92-1.14 µs (DSP48E2); 490-670, 1.4-1.9 µs with a LUT divider | E |
| **per-track broken-line solve, banded (bordered band, m = 5, b = 1)** | 1,450-2,150 | 17 (+12 in parallel) | about 1,500-2,250 / 2,250-3,350 | the same as dense; 168-212 clocks, 0.47-0.59 µs if the two directions decouple | E; operation scaling L |
| the same, with the inner top, second or skip (4 distinct matrices from the empty choices: 4 factorisations, 9 substitutions) | about 4,500-5,300 | 4 × 17 | about 4,700-5,500 / about 7,000-8,200 | about the same as one solve, if the 4 run in parallel | E |
| Kalman refit, update only, 8 sequential updates | about 8 × 52-67 | 8, one inside each update | 416-536 (measured on DSP48E2 devices) | 8 × 40-55 = 320-440 clocks, 0.89-1.22 µs | L per update (arXiv:1910.12668 §4.1, Tables 1-2); E for 8 |
| Kalman fit given the clusters, at the track finder's per-layer time | — | 8 | — | about 8 × 128 ns = 1.02 µs | L (Schuh: 894 ns for 7 layers at 360 MHz); E for 8 |
| seedlessRefit chain as costed (projection, fetch, sequential ranking and update on 8 (6) surfaces) | — | 8 | about 950 (1,900 per 2 pipelines) | 1.45-2.8 µs | E (`HARDWARE_ESTIMATE.md`, section 9) |
| recorded: the follow-up 2 form (a 16 × 16 coordinate covariance, then the 5-parameter solve) | about 8,200 | 21 | — | — | E (follow-up 2, "Cost") |

- **Per unit on the board:** the banded solve with the top choice takes 3,000-4,500 DSPs per unit on the VP1802
  (21-31 % of the device) and 4,500-6,700 on the VU13P (37-55 %), against 160 for the fixed top-choice fit. With
  the inner top, second or skip it would take 65-76 % of a VP1802's DSPs per unit (at most 1 unit per board), and more than a VU13P
  holds.
- **Against the Kalman update:** the per-track solve needs 3-7 times the DSPs of 8 Kalman updates (3-5 for the banded
  form) and about the same latency (0.5-1.0 µs against 0.9-1.2 µs). Its operation count is the lower one only in software, where
  multiplications are reused; at one track per clock every multiplication is its own DSP.

**The accuracy side** [M; TTbar test; core width ± error (95 % width), µm; b/c-daughter d0 / prompt z0 / displaced
d0]:

| fit | true own clusters (the ceiling) | the ranker's top choice (two-step, 50 trees × depth 4, regression-fitted step 1) |
|---|---|---|
| seedlessRefit as stored (Kalman; its own cluster choice in both columns) | 19.8 / 89.4 (1502) / 365 | 19.8 / 89.4 (1502) / 365 |
| **per-track broken-line** | **19.5 / 81.5 (498) / 193** | **22.0 / 87.8 (1319) / 731** |
| fixed tables with the ladder bit, 6-10 % of tracks on a per-track fall-back | 19.4 / 85.0 (557) / 210 | 22.0 / 92.0 (1333) / 735 |
| fixed tables with the ladder bit, every track on a table set (the hardware form) | 20.2 / 85.6 / 215 | 22.8 / 92.8 (1335) / 756 (the reported chain, broken-line step 1) |

**What is measured of the shortcut's cost** (fixed tables against the per-track solve, same inputs):
- **Cores:**
  - prompt z0 +3.5 to +4.1 µm with the true clusters and +4.2 µm with the ranker's top choice;
  - b/c-daughter d0 within 0.7 µm (0.0 with the ranker's choice);
  - displaced d0 +17 to +22 µm with the true clusters, +4 µm with the ranker's choice (wrong clusters dominate
    there).
- **Tails:**
  - the 95 % width of prompt z0 is 498 → 557 µm with the true clusters;
  - the share of tracks with a χ² probability below 1 % is 10.8 % → 18.2 %, mostly tracks on 5-6 surfaces, where
    the radius spread inside a ladder group adds up; this feeds the ejection decisions.
- **The 15 % of tracks in bins with model-computed sets:** 4-8 % wider there.
- The per-track solve itself beats seedlessRefit in prompt z0 (81.5 against 89.4 µm with the true clusters; 87.8
  against 89.4 with the ranker's choice). So the fixed tables are not the reason the chain trails seedlessRefit on
  displaced tracks; the cluster choice is.

**What is not measured:**
- **The per-track uncertainty.** The fixed tables give the bin's covariance; a per-track solve gives one that
  follows the exact radius and pT inside the bin. Whether the track MVAs or the downstream triggers gain from it is
  untested (the desk argument in item 2 of the board budget says it adds no measurement-dependent information).
- **Robustness to real-detector effects:** misalignment, module positions away from the two nominal ladder-group
  radii per layer, material different from the model the sets were computed with. Every number here uses the
  simulation's ideal geometry and the same material model as the tables, so none of these effects is in them. The
  tables encode per-bin geometry, so they would have to be recomputed from the alignment, and possibly with more
  ladder groups. The per-track solve takes aligned positions directly.
- **Table regeneration:** how often, from which alignment payload, and loading 9-28 Mbit per board. Not studied.
- **Fixed-point behaviour of the per-track solve** (17 dependent pivots at 18-27 bits): not emulated.
- **In between, not costed:** tables with a linear correction in the crossing radius and 1/pT inside a bin. That
  is the part the per-track solve adds ("the cluster radius exactly, per track", 3.5 µm in prompt z0, in follow-up
  2).

**Answer, plainly.**
- **Yes:** the broken-line fit is cheap because the solve is done once per bin offline and stored as coefficients,
  so each track needs a table read and a dot product: 80 DSPs and about 45 ns.
- **Doing the solve per track** costs 1,500-2,900 DSPs per pipeline on the VP1802 (2,250-4,300 on the VU13P) and
  0.5-1.0 µs. That is the latency of the
  Kalman refit's updates, and more DSPs.
- **The shortcut's measured price** is about 4 µm in the prompt z0 core, nothing in the b/c-daughter d0 core, and
  wider tails (χ² tail share 10.8 → 18.2 %).
- **Its unmeasured price** is robustness to alignment and material, the per-track uncertainty, and the table
  regeneration workflow.

### Recorded study (superseded by the consolidated tables above): the final tables at 240 MHz, VU13P and VP1802, one output destination

(The first final tables of 2026-11-24, written before the I/O ruling, the GMT ruling and the 360 MHz
ruling; kept as a record. The measured final-fit table that stood here is now in the consolidated part.)

**Everything per time slice (one event every 450 ns, its own 2 track input links), in processing order. Numbers:
[M] measured in this study; [given] by the physicist or by the shared-network study; [looked up] with source;
[E] estimated (arithmetic or rough). Percentages are of a VU13P / of a VP1802.**

**Devices** [given by the physicist; VP1802 from the vendor table]:

| | LUTs | flip-flops | block RAM (36 kb) | UltraRAM (288 kb) | DSPs | SLRs | links |
|---|---|---|---|---|---|---|---|
| VU13P | 1,728,000 | 3,456,000 | 2,688 | 1,280 | 12,288 DSP48E2 | 4 | 128 transceivers, up to 32.75 Gb/s |
| VP1802 (board with 30 QSFP) | 3,360,896 | 6,721,792 | 4,941 (174 Mb) | 2,549 (717 Mb) | 14,352 DSP58 | 4 | 120 links, 25 Gb/s NRZ or 56 / 112 Gb/s PAM4 |

Flip-flops are not tabulated: trees use about 0.45 per LUT (conifer) and the devices have 2 per LUT; they never bind.

**Rulings applied:** every track is processed (104 per link is the limit); clean-track MVA as trees; start-radius MVA
as a distilled output of the shared network; |d0| beside the d0 variance in the network; broken-line fit in both
steps; slots 8 / 4 / 8 / 4; score threshold 0.1 and price 100 (†). **The physicist's reading, stated plainly: the
inner top or second (4 combinations) has no "empty" option; the comparison of interest is the top choice on the outer
layers with the inner top, second or skip (9 combinations), which is this study's "inner top, second or skip".**

#### Stages, per time slice (two full-rate track pipelines)

Bold: the alternative used in the "recommended" selection below. Classes: **A** once per event (one instance serves
k slices if its busy time per event is at most 108 / k clocks); **B** per cluster stream (each slice's clusters
arrive over its whole 450 ns on its own links: scales with k); **C** per track (see the note after the table);
"per slice": physical links or output streams of that slice.

| stage | alternative (choose one where several) | LUTs (VU13P % / VP1802 %) | block RAM | UltraRAM | DSPs | links per slice | clocks (track path) | class | per additional time slice | label |
|---|---|---|---|---|---|---|---|---|---|---|
| 1a. track link receive, unpack, 360 → 240 MHz | 2 links of 96-bit tracks (104 each) | 4k (0.2 % / 0.1 %) | – | – | 0 (0.0 % / 0.0 %) | 2 (25 Gb/s) | 3-6 | per slice | + the same | E rough |
| 1b. cluster link receive, unpack | 12,000 / 16,000 clusters of 32 bits | 40k-55k (2.3-3.2 % / 1.2-1.6 %) | – | – | 0 (0.0 % / 0.0 %) | 39 / 52 at 25, 30 / 40 at 32.75, 18 / 23 at 56, 9 / 12 at 112 Gb/s | off the track path | B | + the same | E (links from the physicist's sizing) |
| 2. raw cluster buffer (32 bits, up to 4 µs, FIFO per lane) |  | 5k (0.3 % / 0.1 %) | – | 63-104 (4.9-8.1 % / 2.5-4.1 %) | 0 (0.0 % / 0.0 %) |  | off the track path | B | + the same | E |
| 3. cluster preprocessing | **tables** (module and direction transforms as lookups) | 60k-220k (3-13 % / 1.8-6.5 %) | 240-1,250 (9-47 % / 5-25 %) | – | 0-300 (0.0-2.4 % / 0.0-2.1 %) |  | 12-25 per cluster, off the track path | B | + the same | F: CLUSTER_PREPROCESSING.md |
|  | arithmetic (alignment and curvature computed) | 60k-220k (3-13 % / 1.8-6.5 %) | 180-220 (6.7-8.2 % / 3.6-4.5 %) | – | 770-1,900 (6-15 % / 5-13 %) |  | same | B | + the same | F |
| 4. sort into the store, unpacked 72-bit form held for 4-5 events | **sorted list + start-and-count per cell** | 20k-40k (1.2-2.3 % / 0.6-1.2 %) | – | 31-38 (2.4-3.0 % / 1.2-1.5 %) | 0 (0.0 % / 0.0 %) |  | sort 108-216 per event before the tracks; +2 per fetch (in 5, 8) | A, busy 108-216 clocks per event ≥ the 108-clock period: one sorter per slice | + the same | E |
|  | simple grid (K slots per cell) | 10k-20k (0.6-1.2 % / 0.3-0.6 %) | – | 420-770 (33-60 % / 16-30 %) | 0 (0.0 % / 0.0 %) |  | no sort | B (memory per slice) | + the same | E |
|  | simple grid in block RAM (3 events) | 10k-20k (0.6-1.2 % / 0.3-0.6 %) | 1,400 (52 % / 28 %) | – | 0 (0.0 % / 0.0 %) |  | no sort | B | + the same | E |
| 5. step-1 projection (8 surfaces), fetch, differences, keep the nearest 8 / 4 |  | 60k (3.5 % / 1.8 %) | – | – | 160 (1.3 % / 1.1 %) |  | 19-27 | C | + the same (own pipelines; see the interleave below) | E |
| 6. ranking round 1 (outer surfaces, 24 forests per pipeline) | 20 trees × depth 3, high / low cost | 80k / 29k (4.6 / 1.7 % ; 2.4 / 0.9 %) | – | – | 0 (0.0 % / 0.0 %) |  | 11-14 | C | as 5 | M nodes, E LUTs |
|  | 35 trees of depth 3 | 137k / 51k (7.9 / 2.9 % ; 4.1 / 1.5 %) | – | – | 0 (0.0 % / 0.0 %) |  | 12-15 | C | as 5 | M, E |
|  | 20 trees × depth 4 | 160k / 39k (9.3 / 2.3 % ; 4.8 / 1.2 %) | – | – | 0 (0.0 % / 0.0 %) |  | 12-15 | C | as 5 | M, E |
|  | **50 trees × depth 3** | 190k / 72k (11 / 4.2 % ; 5.7 / 2.1 %) | – | – | 0 (0.0 % / 0.0 %) |  | 13-15 | C | as 5 | M, E |
|  | 35 trees of depth 4 | 261k / 66k (15 / 3.8 % ; 7.8 / 2.0 %) | – | – | 0 (0.0 % / 0.0 %) |  | 13-16 | C | as 5 | M, E |
|  | 50 trees × depth 4 | 351k / 92k (20 / 5.3 % ; 10 / 2.7 %) | – | – | 0 (0.0 % / 0.0 %) |  | 14-16 | C | as 5 | M, E |
| 7. first-stage fit (broken-line, OT seed + up to 2 outer clusters, one pass) |  | 2k (0.1 % / 0.1 %) | 10 (0.4 % / 0.2 %) | – | 40 (0.3 % / 0.3 %) |  | 10-12 | C | as 5 | E |
| 8. step-2 projection update, fetch, differences, keep the nearest 8 / 4 |  | 60k (3.5 % / 1.8 %) | – | – | 80 (0.7 % / 0.6 %) |  | 18-21 | C | as 5 | E |
| 9. ranking round 2 (inner surfaces, 24 forests per pipeline) | 20 trees × depth 3, high / low | 80k / 29k (4.6 / 1.7 % ; 2.4 / 0.9 %) | – | – | 0 (0.0 % / 0.0 %) |  | 11-14 | C | as 5 | M, E |
|  | **50 trees × depth 3** | 196k / 72k (11 / 4.2 % ; 5.8 / 2.1 %) | – | – | 0 (0.0 % / 0.0 %) |  | 13-15 | C | as 5 | M, E |
|  | 50 trees × depth 4 | 381k / 96k (22 / 5.6 % ; 11 / 2.9 %) | – | – | 0 (0.0 % / 0.0 %) |  | 14-16 | C | as 5 | M, E |
| 10. final fit (broken-line, one pass) and choice | top choice | 5k (0.3 % / 0.1 %) | – | 40 (3.1 % / 1.6 %) | 160 (1.3 % / 1.1 %) |  | 10-12 | C | as 5 | E |
|  | inner top or second (4 combinations; no skip) | 8k (0.5 % / 0.2 %) | – | 110 (8.6 % / 4.3 %) | 696 (5.7 % / 4.8 %) |  | 20-25 | C | as 5 | E |
|  | **inner top, second or skip (9 combinations)** | 10k (0.6 % / 0.3 %) | – | 110 (8.6 % / 4.3 %) | 2,220 (18 % / 15 %) |  | 22-27 | C | as 5 | E |
| 11a. track MVAs: clean-track trees (by ruling; in parallel with 11b, so the stage latency is the network's) | **(a) 100 trees × depth 3 per window, two copies (present)** | 33k (1.9 % / 1.0 %) | – | – | 0 | | 12, in parallel | C | as 5 | given (shared-network study, measured there) |
| | (b) 100 trees × depth 4 per window, two copies: +0.0013 nats prompt, +0.0076 displaced; no gain at the 10 % working point | 69k (4.0 % / 2.1 %) | – | – | 0 | | 13, in parallel | C | as 5 | given |
| 11b. track MVAs: network (start-radius as its distilled output; \|d0\| beside the d0 variance) | **six outputs (distilled), 1,554 multiplications per track, 8 bits: no packing** (98,302 LUTs with the present clean trees) | 65k (3.8 % / 1.9 %) | – | – | 2,583 (21 % / 18 %) |  | 33-46 | C | as 5 | given |
|  | the same, packed: VU13P two INT8 per DSP48E2 (÷ 1.75) / VP1802 three-element dot product per DSP58 (÷ 2.5-3) | 65k (3.8 % / 1.9 %) | – | – | 1,476 (12 %) / 861-1,033 (6.0-7.2 %) |  | 33-46 | C | as 5 | E from looked-up packing |
|  | all in one network (6,072 multiplications; includes the clean output, against the ruling) | 229k (13 % / 6.8 %) | – | – | 10,052 (82 % / 70 %) |  | 36-50 | C | as 5 | given; packed 5,744 / 3,351-4,021 |
|  | all trees (no network; against the ruling) | 842k (49 % / 25 %) | – | – | 0 (0.0 % / 0.0 %) |  | 14 | C | as 5 | given |
| 12. output formatting and transmit (256-bit tracks) | 96-bit input (208 tracks) | 10k (0.6 % / 0.3 %) | – | – | 0 (0.0 % / 0.0 %) | 6 at 25 Gb/s, 5 at 32.75, 3 at 56, 2 at 112 | 2-4 | per slice | + the same | E |
|  | 128-bit input (156 tracks) | 10k (0.6 % / 0.3 %) | – | – | 0 (0.0 % / 0.0 %) | 4 / 4 / 2 / 1 | 2-4 | per slice | + the same | E |

**Notes to the stage table.**
- **(C) stages.** A full link carries 104 tracks in about 433 ns
  (156 words at 360 MHz), so with k slices whose events arrive 450 / k ns apart the packets of different slices
  overlap for most of the period.
  - *Own pipelines, sized for k × full links (no queue):* each (C) stage is needed k times (+ the same per slice).
  - *Shared pipelines with a queue* were studied (item 4 of the board-budget section) and are **dropped by the
    physicist's ruling of 2026-11-24: latency must stay fixed, no queues.** What remains possible at fixed latency is
    the deterministic interleave of two streams into one pipeline (next subsection).
  - The coefficient tables of stages 7 and 10 sit in dual-port memories: one copy per pair of pipelines.
- **Class A, the one true per-event stage here is the sort** into the store: its busy time is 108-216 clocks per
  event (two passes at the cluster rate), at least the 108-clock period of one slice, so it cannot serve a second
  slice; each slice needs its own sorter (+ the same per slice). Event bookkeeping (timers, buffer pointers) is A with
  a busy time of a few clocks and serves any k; it is small and not tabulated.
- **Bit widths and DSP packing** [looked up; applied as E]:
  - DSP48E2 (VU13P): two INT8 products sharing one operand per DSP, about 1.75 multiply-accumulates per DSP in
    practice ([Xilinx WP486, "Deep Learning with INT8 Optimization on Xilinx Devices"](https://www.edge-ai-vision.com/2016/11/deep-learning-with-int8-optimization-on-xilinx-devices/)).
  - DSP58 (VP1802): INT8 mode = a three-element dot product of 9-bit × 8-bit operands into the post-adder, replacing
    the 27 × 24 multiplier ([AMD AM004, Design Entry](https://docs.amd.com/r/en-US/am004-versal-dsp-engine/Design-Entry);
    [AM004 Overview](https://docs.amd.com/r/en-US/am004-versal-dsp-engine/Overview)). I apply ÷ 2.5-3 (layer sizes are
    not all multiples of 3). Running the DSP58 at a multiple of the 240 MHz fabric clock would halve the count again;
    not applied.
  - **Packing applies only to the network** (8-bit weights × 8-bit activations, the format of the recommended
    design). **It cannot be used for:** the fits (cluster differences 16-18 bits, coefficients 18 bits, products of
    27 × 18 or wider), the χ² (18 × 18 into 36-48-bit sums), the projections (18-27 bits), the arithmetic form of the
    preprocessing (positions 16-20 bits). The rankers are trees and use no DSPs.
- **Clocks** are at 240 MHz on the track path; stages 1b-4 run before the tracks arrive (the unpacking starts 2-3
  periods, 0.9-1.4 µs, before the event's tracks; it is not on the track path).
- **Changed against the earlier budget tables:** this table counts the logic around the rankers that the earlier
  per-slice totals left out (projection, fetch, keep-nearest selection about 120k LUTs, link and output logic about
  55-70k, the sorter 20-40k, the coefficient tables 40-110 UltraRAM). Slice counts below are therefore lower than in
  the "Revision of 2026-11-24" tables.

#### Summary: complete selections

| selection | ranker | final fit | preprocessing | store | track MVAs (clean trees always) | TTbar test: b/c d0 / prompt z0 / displaced d0 [M] |
|---|---|---|---|---|---|---|
| lean | 20 trees × depth 3, high cost | top choice | tables | sorted list | six-output network, packed | 25.1 / 98.5 / 958 µm |
| **recommended** | 50 trees × depth 3, high cost | inner top, second or skip | tables | sorted list | six-output network, packed | 21.8 / 91.8 / 503 µm (measured with the regression-fitted step 1; the broken-line step 1 is equal within errors for 50 trees × depth 4 and 20 trees × depth 3) |
| best resolution | 50 trees × depth 4, high cost | inner top, second or skip | arithmetic | sorted list | six-output network, not packed | 21.5 / 91.0 / 468 µm |
| seedlessRefit | | | | | | 19.8 / 89.4 / 365 µm |

Per time slice [E]; percentages of VU13P / VP1802:

| selection | LUTs | block RAM | UltraRAM (25 Gb/s cluster links) | DSPs, VU13P | DSPs, VP1802 | track-path clocks, end to end |
|---|---|---|---|---|---|---|
| lean | 524-719k (30-42 % / 16-21 %) | 250-1,260 (9-47 % / 5-26 %) | 153-179 (12-14 % / 6-7 %) | 1,916-2,216 (16-18 %) | 1,301-1,773 (9-12 %) | 117-156, 0.49-0.65 µs |
| recommended | 750-945k (43-55 % / 22-28 %) | 250-1,260 (9-47 % / 5-26 %) | 223-249 (17-19 % / 9-10 %) | 3,976-4,276 (32-35 %) | 3,361-3,833 (23-27 %) | 133-173, 0.55-0.72 µs |
| best resolution | 1,096-1,291k (63-75 % / 33-38 %) | 190-230 (7-9 % / 4-5 %) | 223-249 (17-19 % / 9-10 %) | 5,853-6,983 (48-57 %) | 5,853-6,983 (41-49 %) | 135-175, 0.56-0.73 µs |

Time slices per board [E] (LUTs to 70 %, other resources to 100 %; 12,000 / 16,000 clusters where they differ;
binding resource in brackets). Own track pipelines only (fixed latency, by ruling):

| selection | pipeline model | VU13P, 25 Gb/s | VU13P, 32.75 Gb/s | VP1802, 25 Gb/s | VP1802, 56 Gb/s | VP1802, 112 Gb/s |
|---|---|---|---|---|---|---|
| lean | own pipelines per slice | 1-2 (links, LUTs) | 1-2 (LUTs) | 2 (links) | 3-4 (LUTs; links at 16,000) | 3-4 (LUTs) |
| **recommended** | own pipelines | 1 (LUTs) | 1 (LUTs) | 2 (links) | **2-3 (LUTs)** | **2-3 (LUTs)** |
| best resolution | own pipelines | 0-1 (LUTs) | 0-1 (LUTs) | 1-2 (links, LUTs) | 1-2 (LUTs) | 1-2 (LUTs) |

- Ranges: the lower end with the cluster lanes' upper LUT estimate (220k) and the upper DSP and block-RAM ends, the
  upper end with the lower ones. Block RAM binds only with 7-bit-angle preprocessing tables (1,250 per slice).
- **What binds:** on the VU13P the LUTs (the recommended selection fits one slice); on the VP1802 the links at
  25 Gb/s and the LUTs at 56 and 112 Gb/s. DSPs do not bind once the network is packed; unpacked, the best-resolution
  selection is DSP-bound at 2 on the VP1802.
- "0-1" for the best-resolution selection on a VU13P: at the upper LUT estimate one slice exceeds 70 % of the
  device.


### Recorded study (superseded by the consolidated tables above): the SmartPixels-augmented I/O at 240 MHz, outputs to CL1 and the GTT only

**The ruling.** The Apollo's track links to Correlator Layer 1 and to the GTT are replaced by one set of links to the
SmartPixels board, which then feeds both. Per eta sector: **2 input links at 25 Gb/s carrying 104 tracks of up to
192 bits (3 link words)**, i.e. 4 input links per Apollo, "2 tracks every 3 word clocks" per eta sector. Outputs: to
Correlator Layer 1 and to the GTT, **208 tracks of 256 bits each per nonant and time slice**. **Assumption to flag:
the GMT link stays on the Apollo** (superseded: by the later ruling the board feeds the GMT too). The 128-bit-format conflict of the previous subsection is resolved by this
ruling: up to 192 bits per track, 104 per eta sector, covariance included. Latency stays fixed; the inner fit is the
top choice or the inner top, second or skip; both eta sectors of a nonant share one cluster store (no eta duplication; the 28 % of
the previous subsection remains the cost of splitting them).

**A unit** = one nonant in one time slice = both eta sectors = 2 input streams (one per eta sector, each 2 links).

**1. Track rate and fixed-slot interleaves** [E, from the link format]. Each eta-sector stream delivers 104 tracks
per 156 word clocks: 0.67 per 360 MHz clock (2 tracks per 3 clocks, one from each of its 2 links, each link one track
per 3 word clocks), 1.00 per 240 MHz clock in the packet (0.96 averaged).

| per-track pipeline clock | streams per pipeline at one track per clock | deterministic? | pipelines per unit (2 streams) |
|---|---|---|---|
| 240 MHz | 1 stream per pipeline (1.00 per clock) | yes, trivially | **2** (as before) |
| 360 MHz, 2 streams (one unit) | 1.33 per clock: needs 2 pipelines, each two-thirds used | yes, but saves nothing | 2 |
| 360 MHz, **3 streams** (1.5 units) | exactly 2.00 per clock → **2 pipelines** | **yes**: 6 links each completing a track every 3 word clocks; each link gets a fixed (pipeline, slot) in a repeating 3-clock pattern, with a fixed delay of 0-2 clocks to align its phase | 1.33 |
| 360 MHz, **4 streams** (2 units) | 2.67 per clock → **3 pipelines**, 8 of every 9 slots used | **yes**: 8 links into 9 slots per 3 clocks, fixed assignment, one idle slot per 3 clocks | **1.5** |
| 360 MHz, 6 streams (3 units) | exactly 4.00 per clock → 4 pipelines | yes | 1.33 |
| 480 MHz | 0.50 per stream per clock → 2 streams per pipeline | yes, with a fixed re-timing of the 3-word tracks | 1 |

- **What the interleave saves:** at 360 MHz, 25 % of the per-track logic for 2 units (3 pipelines instead of 4) and
  33 % for 3 units (4 instead of 6). The cluster side does not shrink (each unit's clusters are its own), except that
  its lanes carry 50-57 instead of 75-86 clusters per clock at 360 MHz.
- **Its price:** a 360 MHz per-track pipeline, and pipelines that serve tracks of two units must read both units'
  cluster stores: the fetched candidates (up to 4 surfaces × 32 candidates per track) cross between the units' SLRs
  unless the stores are placed beside the pipelines. That is a place-and-route question; I give no number.
- The 6-word gap of each packet leaves idle slots in every pattern; all assignments are fixed, so the latency is
  fixed per link.

**2. Output links per unit** [E] (208 tracks of 256 bits = 53,248 bits per 450 ns per destination; a link carries
156 words of 64 bits per period at 25 Gb/s, scaled by the line rate):

| line rate | links per destination | to CL1 + GTT | cluster input (12,000 / 16,000) | track input | **total per unit** |
|---|---|---|---|---|---|
| 25 Gb/s | 6 | 12 | 39 / 52 | 4 (25 Gb/s) | **55 / 68** |
| 32.75 Gb/s (VU13P maximum) | 5 | 10 | 30 / 40 | 4 | 44 / 54 |
| 56 Gb/s | 3 | 6 | 18 / 23 | 4 | **28 / 33** |
| 112 Gb/s | 2 | 4 | 9 / 12 | 4 | **17 / 20** |

**3. Per unit, and packed into SLRs** [E; per unit at 240 MHz = 2 per-track pipelines + one cluster stream + one
store; numbers from the stage table; percentages of one SLR taken as a quarter of the device: VP1802 840k LUTs,
3,588 DSPs, 1,235 block RAM, 637 UltraRAM per SLR; VU13P 432k, 3,072, 672, 320]:

| selection | LUTs per unit | DSPs per unit, VP1802 (VU13P) | block RAM | UltraRAM | VP1802: 1 SLR? | VP1802: 2 SLRs | VU13P (prototype) |
|---|---|---|---|---|---|---|---|
| lean (20 trees × depth 3, top choice) | 524-719k | 1,301-1,773 (1,916-2,216) | 250-1,260 | 153-179 | **fits at the lower estimates** (62-86 % of an SLR's LUTs, 36-49 % of its DSPs; block RAM over one SLR only with 7-bit-angle tables) | 31-43 % | 2 SLRs at the lower estimates (61-83 %), 2-3 at the upper |
| recommended (50 trees × depth 3, inner top, second or skip) | 750-945k | 3,361-3,833 (3,976-4,276) | 250-1,260 | 223-249 | no (89-112 % of the LUTs, 94-107 % of the DSPs) | **45-56 % of the LUTs, 47-53 % of the DSPs** | 3 SLRs by the 70 % rule; 1 unit per device |
| best resolution (50 trees × depth 4, inner top, second or skip, arithmetic preprocessing, unpacked network) | 1,096-1,291k | 5,853-6,983 (the same) | 190-230 | 223-249 | no | 65-77 % of the LUTs, **82-97 % of the DSPs** (tight) | 63-75 % of the device; 0-1 unit |

- **Transceivers per SLR:** the VP1802's quad placement was not found; I assume the board's 120 links spread evenly,
  30 per SLR [assumption]. A lean unit in one SLR needs 28-33 links at 56 Gb/s: about one SLR's share.
- No eta duplication: both eta sectors read one store. Splitting them across SLR pairs would cost about 28 % of the
  clusters twice (previous subsection).

**Units per board and boards in the system** (162 nonant-slices; boards = 162 / units, rounded up; LUTs to 70 %;
binding resource in brackets; ranges over the 12,000 / 16,000-cluster sizing and the estimate ranges):

| selection | device, pipeline clock | 25 Gb/s | 56 Gb/s | 112 Gb/s |
|---|---|---|---|---|
| lean | VP1802, 240 MHz | 1-2 units, 81-162 boards (links) | **3-4 units, 41-54 boards** (links at 16,000 clusters, LUTs) | **3-4, 41-54** (LUTs) |
| lean | VP1802, 360 MHz interleave (8 streams → 6 pipelines for 4 units) | 1-2 (links) | 3-4, 41-54 (links) | **4, 41** (SLRs, LUTs 47-64 %) |
| **recommended** | VP1802, 240 MHz | 1-2, 81-162 (links) | **2, 81** (2 SLRs per unit) | **2, 81** |
| recommended | VP1802, 360 MHz interleave (6 streams → 4 pipelines for 3 units) | 1-2 (links) | **3, 54** (links; LUTs 46-59 %) | **3, 54** (LUTs; 4 units would need 68-85 %) |
| best resolution | VP1802, 240 MHz | 1-2, 81-162 (links, LUTs) | 1-2, 81-162 (DSPs, LUTs) | 1-2, 81-162 |
| best resolution | VP1802, 360 MHz interleave (4 streams → 3 pipelines for 2 units) | 1-2 | 2, 81 (DSPs 61-72 %) | 2, 81 |
| lean | VU13P prototype, 240 MHz (25 / 32.75 Gb/s) | 1-2, 81-162 (links, LUTs) | 1-2 at 32.75 Gb/s (LUTs) | — |
| recommended | VU13P prototype | 1, 162 (LUTs) | 1, 162 | — |
| best resolution | VU13P prototype | 0-1 (LUTs: one unit can exceed 70 %) | 0-1 | — |

- **At 25 Gb/s the links bind for every selection** (55-68 links per unit of 120): at most 2 units per VP1802, and
  only 1 at 16,000 clusters.
- **At 56 and 112 Gb/s the logic binds:** the recommended selection packs 2 units per VP1802 at 240 MHz (2 SLRs
  each), 3 with the 360 MHz interleave; the lean selection 3-4; best resolution 1-2.
- The physicist's "3-4 plausible" is reached by the lean selection at 56-112 Gb/s, and by the recommended one only
  with the 360 MHz interleave (3).

**4. Latency into Correlator Layer 1 and the GTT** [E] (track path inside the board; the cluster side is ready
before the tracks):

| selection | clocks at 240 MHz | ns | with the 192-bit unpack (+1-2 clocks) |
|---|---|---|---|
| lean | 117-156 | 488-650 | about 0.49-0.66 µs |
| recommended | 133-173 | 554-721 | about 0.56-0.73 µs |
| best resolution | 135-175 | 563-729 | about 0.57-0.74 µs |

- **Link latencies are not included:** the input and output serialiser/deserialiser and the fibre. No source in this
  study gives them; from general experience about 50-100 ns per link end plus about 5 ns per metre of fibre
  (**an unsourced estimate**, not looked up). With one input and one output hop, about 0.1-0.25 µs more (unsourced).
- **Against the ~1.2 µs gap the physicist named:** about 0.7-1.0 µs end to end (the link part an unsourced estimate) for the recommended selection, inside
  the gap with 0.2-0.5 µs to spare; the 360 MHz interleave does not lengthen this if the stages keep their time in ns.

### Recorded study (superseded by the I/O ruling and the consolidated tables above): track rate per link, the deterministic interleave, and three ways to fill one board

(Written before the ruling that gives the SmartPixels board 4 track input links per Apollo and the outputs to CL1
and the GTT; kept as a record. Its 162 / 81 / 90 boards assumed 2 input links per Apollo and one output destination. Corrected 2026-11-24: this note
first said "no output budget"; its link counts include one output set per unit, 6 links at 25 Gb/s in fill (i), 4 in
fills (ii) and (iii).)


Rulings (2026-11-24): latency fixed, no queues; one SmartPixels board per Apollo (the track finder's board, dual
VU13P), i.e. **162 boards (9 phi nonants × 18 time slices)** as the baseline; target a single VP1802 per board,
prototype a single VU13P; each Apollo sends **2 track links, one per eta sector**; working layout **2 SLRs per eta
sector**. The other session's note (`fpga-build-scoping/HANDOFF_2026-11-24.md`, read only) is reconciled here, not
adopted.

**The track rate, reconciled** [E from the link format looked up earlier: 64-bit words at 360 MHz, 156 words per
450 ns packet plus a 6-word gap]:

| track format | tracks per link per 450 ns | in the packet: per 360 MHz word clock | per 240 MHz clock | averaged over the period: per 360 / 240 MHz clock |
|---|---|---|---|---|
| 96 bits (1.5 words) | 104 | 0.67 (2 tracks per 3 word clocks) | 1.00 | 0.64 / 0.96 |
| 128 bits with covariance (2 words) | 78 | **0.50 (exactly 1 per 2 word clocks)** | 0.75 | 0.48 / 0.72 |

- "1 track every 2 clocks" is the 128-bit format counted in 360 MHz word clocks. It is not 1 per 2 clocks at
  240 MHz (that would be 54 tracks per period, matching neither format).
- **The earlier "1.93 tracks per clock per time slice" is both links in the 96-bit format at 240 MHz (2 × 104 / 108)
  with one pipeline per link: consistent with the link format, not wrong.** At 240 MHz one link needs a full
  pipeline in either format (0.75-1.0 per clock), so the per-slice costs above stand for that clock.
- **A conflict to flag for the physicist.** The rankers' OT inputs and the track MVAs' common list read the OT
  track's covariance diagonal, so this chain needs the **128-bit format: 78 tracks per link**, against the ruling
  that 104 is the truncation limit. Options: accept 78 per link; a third track link per Apollo (3 × 78 = 234 ≥ 208);
  or drop the covariance from the inputs (retrain; not measured).

**When two streams can share one per-track pipeline at fixed latency.** Two streams interleave deterministically
into one pipeline running at one track per clock (the second stream delayed by one clock) only if each stream
delivers at most 0.5 tracks per pipeline clock in fixed slots [E]:

| pipeline clock | 96-bit tracks | 128-bit tracks |
|---|---|---|
| 240 MHz | **no**: 1.00 per clock per link | **no**: 0.75 per clock per link |
| 360 MHz | **no**: 0.67 per link, two links 1.33 per clock | **yes, exactly**: 0.50 per link in fixed alternate slots; the second link delayed by 1 clock; the 6-word gap leaves 6 idle slots per period |
| 480 MHz | yes on rate (0.50 per link), but the slots are irregular (2 tracks per 4 clocks at uneven spacing): needs a fixed re-timing of 1-2 clocks, still deterministic | yes, with slack (0.375 per link); three links would need 1.125 per clock: no |

- **So the interleave works for 128-bit tracks at 360 MHz, and needs 480 MHz for 96-bit tracks.** For scale, the
  track finder's own Kalman filter runs at 360 MHz on a VU13P [looked up earlier: Schuh, slide 19]; 480 MHz for a
  design of this size I consider unlikely to close (not verified).
- At 360 MHz the cluster lanes carry about 50-57 clusters per clock instead of 75-86 (two thirds as many lanes for
  the same cluster rate).

**Per-unit building blocks** [E; recommended selection: 50 trees × depth 3 ranker, inner top, second or skip (top choice in brackets), table
preprocessing, packed network, clean trees 100 trees × depth 3 (100 trees × depth 4: +18k LUTs per pipeline)]:

| block | LUTs | DSPs, VP1802 packed (VU13P packed) [unpacked] | UltraRAM | links (56 Gb/s; 25 Gb/s) |
|---|---|---|---|---|
| one per-track pipeline, recommended | 308k | 1,696-1,785 (2,015) [2,588]; top choice 666-755 (985) [1,558] | 110 coefficient tables (40 for top choice), one copy per pipeline or per pair in the same SLRs | — |
| one per-track pipeline, lean (20 trees × depth 3, top choice) | 193k | 666-755 (985) [1,558] | 40 | — |
| one nonant's cluster stream at 240 MHz lanes | 125-320k | 0-300 | raw 72-92 (78-104 at 25 Gb/s) + store 31-38 | 18-23; 39-52 |
| the same at 360 MHz lanes | 105-247k | 0-200 | the same | the same |
| track links in / out per Apollo (128-bit) | — | — | — | 2 in (25 Gb/s) / 2 out at 56, 4 at 25 Gb/s |

**The three fills of one VP1802** (and the VU13P prototype); all fixed latency; recommended selection, inner top, second or skip,
packed network, 56 Gb/s cluster links unless stated; percentages of VP1802 [VU13P]:

| fill | per-track pipelines and clock | track format needed | LUTs | DSPs | UltraRAM | links | SLR placement and what crosses | latency | boards in the system |
|---|---|---|---|---|---|---|---|---|---|
| **(i) baseline:** one nonant, one time slice; each eta link its own pipeline in its own 2 SLRs | 2 at 240 MHz | either | 741-936k (22-28 %) [43-54 %] | 3,392-3,870 (24-27 %) [4,030-4,330, 33-35 %] | 332-361 (13-14 %) [338-373 at 25 Gb/s, 26-29 %] | 23-28 at 56 Gb/s; 47-60 at 25 Gb/s [of 128] | each eta half in 2 SLRs; the barrel clusters near η = 0 must be in both halves: about 28 % of the clusters (the barrel band \|z\| ≲ 15 cm), 1,000-1,330 bits per clock across the middle boundary (or 11-15 more cluster links at 25 Gb/s) | 133-173 clocks at 240 MHz, 0.55-0.72 µs | **162** |
| **(ii-a)** both eta links of one nonant interleaved into one pipeline (2 SLRs), the other 2 SLRs a second time slice of the same nonant | 2 at 360 MHz (one per slice) | 128-bit (or 96-bit at 480 MHz) | 826k-1.11M (25-33 %) [48-64 %] | 3,392-3,970 (24-28 %) [4,030-4,430, 33-36 %] | 426-480 (17-19 %) [438-504, 34-39 %] | 44-54 at 56 Gb/s; 90-116 at 25 Gb/s | each unit in its own 2 SLRs; nothing crosses between the units (independent events, round-robin, 225 ns apart; the sort is busy a full period, so nothing is shared); inside a unit the pipeline spans 2 SLRs: about 2-4k signals [E rough] | 0.56-0.73 µs if the stages keep their time in ns (200-260 clocks at 360 MHz); 0.37-0.48 µs if they keep their clock counts; + 1 clock for the interleave | **81** |
| **(ii-b)** as (ii-a), but the second unit is the same time slice of the adjacent nonant | 2 at 360 MHz | 128-bit | 813k-1.08M (24-32 %) [47-63 %] | 3,392-3,946 (24-27 %) | 414-464 (16-18 %) | 42-52 at 56 Gb/s; 86-110 at 25 Gb/s | the phi-boundary clusters are shared: about 6 % of the pair's clusters (from the measured 8.2k per sector against 9.3k with the ±0.05 rad overlap) need not be sent twice; they cross between the units, about 280-370 bits per clock | as (ii-a) | **90** (9 nonants pair as 4 pairs + 1 single per time slice) |
| **(iii)** the same-eta links of two adjacent nonants interleaved into one pipeline per eta half | 2 at 360 MHz (one per eta half) | 128-bit | 813k-1.08M (24-32 %) | 3,392-3,946 (24-27 %) | 431-485 (17-19 %) | 42-52 at 56 Gb/s | each eta half in 2 SLRs holding both nonants' clusters of that half; the barrel band of both nonants must reach both halves: 1,240-1,660 bits per 360 MHz clock across the middle boundary | as (ii-a) | **90** |

With the lean selection (20 trees × depth 3 ranker, top choice): (i) 510-705k LUTs (15-21 %) [30-41 %], 1,332-1,810 DSPs
(9-13 %) [1,970-2,270, 16-18 %], 192-221 UltraRAM; (ii-a) 596-880k LUTs (18-26 %), 1,332-1,910 DSPs, 286-340 UltraRAM;
(ii-b) and (iii) 583-850k LUTs, 1,332-1,886 DSPs, 274-345 UltraRAM. Links as for the recommended selection.

- **Resolution: no change expected in any fill.** Every track sees the same computation; the interleave only
  changes when it enters the pipeline. The one physics consequence is the format: 128-bit tracks mean 78 per link
  (above).
- **What the interleave buys:** one per-track pipeline per two links, i.e. **half the boards (81-90 instead of 162)
  with no queue**, at the price of a 360 MHz pipeline and the 128-bit format. At 240 MHz only fill (i) is possible.
- **Both eta sectors in one place (ii)** removes the duplication of the barrel band near η = 0 (about 28 % of a
  nonant's clusters by geometry). Per event only 2.0 % of the window clusters are actually reached by tracks of both
  eta halves (3.6 % on IL1, none on the discs) [M, `eval/eta_overlap.json`], but a store filled before the tracks
  must hold every cluster either half could reach, i.e. the luminous region's band on the barrel [E].
- **Adjacent nonants (ii-b, iii)** save about 6 % of the cluster links of the pair; 9 nonants do not pair evenly,
  so 90 boards rather than 81.
- **Room left:** every fill uses at most a third of a VP1802. By resources the device would hold four units of
  fill (ii) (one per SLR, 413-555k LUTs each, about half of an SLR; 4 × 22-27 links at 56 Gb/s), i.e. about 41-45
  boards; whether one unit fits a single SLR at 360 MHz is a place-and-route question.
- **On the VU13P prototype:** fill (i) at 240 MHz fits (43-54 % of the LUTs); fill (ii-a) needs 48-64 % at
  360 MHz with 90-116 of the 128 transceivers at 25 Gb/s: possible on paper, demanding to close.
- **SLR crossing capacity:** not found in the material looked up (AMD UG949 and UG909 say to read the number of
  super long lines per boundary from Vivado, `NUM_TOP_SLLS`); from memory about 17,000 per boundary on the VU13P,
  unverified. The crossings estimated above (1-4k signals) would be a fraction of that.

## Summary (one page)

### The reported chain from 2026-11-24 (the physicist's ruling): broken-line fit in both steps

Two steps; step 1 and the final fit both on the broken-line ladder-bit tables (no disc bits); slots 8 / 4 / 8 / 4
outer and inner; score threshold 0.1 and price 100 (†); mixed training (TTbar 1, 2, 3, 5, 7 + H→ττ 1, 2, 3). Core
width ± error (95 % width), µm [M]; `eval/fu7_reported_chain.json`. The regression-fitted step 1 is the comparison
line; change against it with the paired error.

| ranker | choice | TTbar: b/c d0 | prompt z0 | displaced d0 | prompt d0 | change against the regression-fitted step 1: b/c d0 / prompt z0 / displaced d0 | H→ττ: prompt z0 | displaced d0 |
|---|---|---|---|---|---|---|---|---|
| — | seedlessRefit as stored | 19.8 ± 0.7 (673) | 89.4 ± 1.1 (1502) | 365 ± 49 (8481) | 36.3 | | 92.0 ± 2.4 (1477) | 741 ± 132 |
| 50 trees × depth 4 | top choice | 22.8 ± 1.3 (604) | 92.8 ± 1.1 (1335) | 756 ± 77 | 38.5 | +0.2 ± 0.4 / +0.6 ± 0.4 / +12 ± 36 | 94.8 ± 2.5 (1126) | 1151 ± 234 |
| 50 trees × depth 4 | inner top or second | 22.1 ± 1.2 (600) | 90.8 ± 1.0 (982) | 708 ± 75 | 37.7 | (not run for the comparison line) | 93.2 ± 2.5 (875) | 1149 ± 238 |
| 50 trees × depth 4 | **inner top, second or skip, price 100** | **21.5 ± 1.0 (633)** | **91.0 ± 1.0 (1041)** | **468 ± 49** | 37.8 | 0.0 ± 0.2 / −0.1 ± 0.2 / +2 ± 15 | **93.7 ± 2.5 (1019)** | **800 ± 236** |
| 20 trees × depth 3 | top choice | 25.1 ± 1.5 (1010) | 98.5 ± 1.3 (3167) | 958 ± 85 | 40.3 | −0.8 ± 0.5 / +0.2 ± 0.4 / +15 ± 43 | 100.9 ± 3.1 (2786) | 1477 ± 273 |
| 20 trees × depth 3 | inner top or second | 23.8 ± 1.3 (859) | 94.7 ± 1.2 (1999) | 898 ± 75 | 38.9 | (not run) | 95.4 ± 2.4 (1988) | 1362 ± 233 |
| 20 trees × depth 3 | inner top, second or skip, price 100 | 22.3 ± 1.1 (722) | 94.5 ± 1.2 (1812) | 542 ± 56 | 38.9 | −0.4 ± 0.3 / +0.2 ± 0.3 / −18 ± 22 | 96.6 ± 2.5 (1866) | 892 ± 224 |

Combined test sample (TTbar + H→ττ), inner top, second or skip at price 100: 50 trees × depth 4: 21.4 ± 1.0 / 91.3 ± 1.2 / 523 ± 51 µm;
20 trees × depth 3: 22.2 ± 1.1 / 94.5 ± 1.2 / 601 ± 54 µm (seedlessRefit 19.8 / 89.8 / 418).

- **The switch changes no headline number by more than about two paired errors on TTbar**; on H→ττ the broken-line
  step 1 is better for displaced tracks (−148 ± 83 µm with 50 trees × depth 4, −113 ± 91 with 20 trees × depth 3).
- What it costs: disc windows 10-55 % wider in their cores (item 1 of "Board budget and time slices"); what it gives:
  one fit everywhere, a step-1 update of 20 instead of 52 multiplications, and one family of coefficient tables.
- The 50 trees × depth 3 ranker was scanned with the regression-fitted step 1 only (item 3): prompt z0
  91.8 µm, 0.7 ± 0.3 µm from 50 trees × depth 4. Not rerun with the broken-line step 1.


### Board budget and time slices (2026-11-22; section of that name; every resource number estimated)

(The board numbers here are superseded by the consolidated final tables at the top: VP1802 and VU13P, 360 MHz,
outputs to CL1, the GTT and the GMT.)

- **Revised 2026-11-24 (rulings: no track truncation, own pipelines per slice; the VP1802 board with 120 links at
  25, 56 or 112 Gb/s).** Time slices per board, track MVAs as trees, 12,000 / 16,000 clusters [E]:
  at **25 Gb/s the links give 2** (47-60 links per slice); at **56 Gb/s the links give 5 / 4 and the LUTs decide:
  3 with the 50 trees × depth 3 ranker, 2 with 50 trees × depth 4, 4-5 with 20 trees × depth 3** (high-cost case); at **112 Gb/s the links give 9 / 7
  and the LUTs give 2-6** (high cost) **or 5-9** (low cost). With the track MVAs as a network of 3,000
  multiplications per track the DSPs give 1-2 at every line rate. Output needs 6 links of the 25 Gb/s class for
  208 tracks of 256 bits (4 for 156). The VP1802's LUT and DSP totals are still unverified.
- On a VU13P (128 transceivers at up to 32.75 Gb/s): **2 slices at 25 Gb/s, 3 at 32.75 Gb/s**, set by the cluster
  input links.
- **Memory does not bind if the cluster store is a sorted list with a per-cell pointer**: with the clusters held raw
  (32 bits) until 2-3 periods before their tracks, about 95-150 UltraRAM blocks per slice (raw buffer 63-104, unpacked
  list 30-45); as a simple grid it would (480-870 blocks).
- **LUTs come next.** Ranker scan [M]: the knee is at 140-190k LUTs per pipeline; **50 trees × depth 3 is the
  smallest ranker within 1 µm of the 50 trees × depth 4 prompt numbers** (prompt z0 +0.7 ± 0.3 µm) at 193k LUTs per pipeline
  against 367k.
- **(Recorded study, not applicable under the ruling that all 104 tracks per link are processed.)** Track pipelines
  could be shared between slices at the measured occupancy [M]: a phi sector receives 20.8 tracks
  per TTbar event (99 %: 42; link capacity 104 each); 2 shared pipelines serve 6 slices and 3 serve 9 with waits of
  4-6 clocks at the 99.9 % point. Sized for 2 × or 3 × that occupancy, 9 slices need 7 or 10 pipelines. **Question
  for the physicist: at how many tracks per sector does the track finder truncate?**
- **With the measured track-MVA designs (2026-11-24) the recommended design (six-output network + clean-track trees,
  2,583 DSPs per slice) makes the DSPs bind:** on the VP1802 board **2 slices at 25 Gb/s (links), 3-5 at 56 and
  112 Gb/s with the top-choice fit (DSPs; 3-4 with the 50 trees × depth 3 ranker), 2 with the inner top, second or skip fit**. All trees: LUTs
  bind at 1-2 (842k LUTs per slice for the seven track MVAs as trees, two copies). All in one network: 1. Cluster
  preprocessing as table lookups (0-300 DSPs instead of up to 1,900) is worth about one slice. VP1802 totals
  unverified.
- **Latency** of the full chain with the recommended track-MVA design: 124-158 clocks (0.52-0.66 µs) with the top
  choice, 137-173 (0.57-0.72 µs) with the inner top, second or skip; with all trees 105-126 and 118-141.
- **Step 1 as the broken-line fit** gives the same headline as the regression-fitted step 1; it does not narrow the
  windows, and disc group bits do not fix that (prompt z0 +1.5 ± 0.5 µm worse). **By the physicist's ruling of
  2026-11-24 it is the reported chain** (table at the top). Inner slots 4 / 4 / 4 / 4 cost 1.1-1.3 µm of prompt z0.
- **With fixed tables the fit's covariance is a table entry of the bin** and carries no per-track information for
  the track MVAs; residuals, χ² terms, kinks, scores and empty-surface codes are per track and cheap (about 255
  multiplications for all).
- The VP1802 figures are from memory and unverified; input bit widths for the ranker are not done.

### The adopted form on one table (same test tracks, TTbar 9 and 10)

(The 2026-11-22 form: regression-fitted step 1, TTbar-only rankers. Superseded by the reported chain at the top;
kept for the record.)

Two steps; slots 8 / 4 / 8 / 4 on outer and inner surfaces; score threshold 0.1 (†). Core width ± error with the
95 % width in brackets, µm [M]. Multiplications per pipeline at the mean of 3.7 surfaces, including the step-1 fit
(38) and the projection update (40) [E]. LUTs: scoring forests of both steps, both pipelines, at 12 LUTs per trained
node / at 1.5 per node plus 20 per tree [E]. Clocks at 240 MHz [E].

| ranker | fit and choice | b/c-daughter d0 | prompt z0 | displaced d0 | multiplications | LUTs per processor, high-cost / low-cost | clocks |
|---|---|---|---|---|---|---|---|
| — | **seedlessRefit as stored** | 19.8 ± 0.7 (673) | 89.4 ± 1.1 (1502) | 365 ± 49 (8481) | Kalman arithmetic | — | 349-682 |
| 20 trees × depth 3 | regression-fitted coefficients, top choice (comparison line) | 27.9 ± 1.6 (890) | 109.6 ± 1.6 (3374) | 800 ± 63 (9254) | 175 | 159k (9 %) / 58k (3 %) | 110-131 |
| 20 trees × depth 3 | broken-line ladder-bit tables, top choice | 25.1 ± 1.4 (1008) | 98.8 ± 1.3 (3248) | 967 ± 79 (10224) | 115 | same | 110-131 |
| 20 trees × depth 3 | the same, inner top or second | 24.0 ± 1.3 (909) | 94.5 ± 1.1 (2021) | 925 ± 76 (10065) | 208 | same | 121-144 |
| 20 trees × depth 3 | the same, inner top, second or skip, price 100 † | 22.9 ± 1.1 (763) | 94.2 ± 1.1 (1909) | 548 ± 56 (10277) | about 390 | same | 123-146 |
| 20 trees × depth 3 | the same, inner top, second or skip, model's 9.21 | 25.5 ± 1.4 (729) | 120.0 ± 2.3 (2719) | 466 ± 54 (10181) | about 390 | same | 123-146 |
| 20 trees × depth 3 | the same, inner top, second or skip, price 16 (chosen on the validation file) | 23.5 ± 1.1 (706) | 104.7 ± 1.5 (2599) | 492 ± 54 (10181) | about 390 | same | 123-146 |
| 50 trees × depth 4 | regression-fitted coefficients, top choice (comparison line) | 26.2 ± 1.5 (513) | 102.7 ± 1.5 (2111) | 670 ± 50 (9000) | 175 | 710k (41 %) / 185k (11 %) | 110-131 |
| 50 trees × depth 4 | broken-line ladder-bit tables, top choice | 22.8 ± 1.3 (539) | 92.6 ± 1.0 (1394) | 742 ± 78 (10350) | 115 | same | 110-131 |
| 50 trees × depth 4 | the same, inner top or second | 22.4 ± 1.2 (510) | 90.5 ± 1.0 (972) | 718 ± 80 (10028) | 208 | same | 121-144 |
| 50 trees × depth 4 | **the same, inner top, second or skip, price 100 †** | **21.4 ± 1.0 (537)** | **91.0 ± 1.0 (1035)** | **473 ± 56 (9821)** | about 390 | same | 123-146 |
| 50 trees × depth 4 | the same, inner top, second or skip, model's 9.21 | 24.7 ± 1.3 (633) | 112.8 ± 1.8 (1844) | 426 ± 50 (9697) | about 390 | same | 123-146 |
| 50 trees × depth 4 | the same, inner top, second or skip, price 16 (chosen on the validation file) | 22.6 ± 1.1 (603) | 99.4 ± 1.4 (1698) | 452 ± 53 (9722) | about 390 | same | 123-146 |

- Every track is on fixed coefficient sets here (7,139 sets: 985 from training tracks, 6,154 computed from the
  model). The seedlessRefit clocks are the hardware document's estimate for the Kalman refit.
- **Best hardware-form line: 50 trees × depth 4, inner top, second or skip at the frozen price of 100: 1.08 ×, 1.02 × and 1.30 ×
  seedlessRefit**, with a narrower 95 % width in prompt z0 (1,035 against 1,502 µm) and b/c-daughter d0 (537 against
  673 µm).
- **The in-between price picked on the validation file by the pre-stated rule is 16.** On the test files it gives
  displaced tracks 452 instead of 473 µm and costs prompt z0 8 µm (99.4 instead of 91.0): a poor trade. The
  validation curve is shallow between 12 and 75.
- The model's own 9.21 is too low on fixed tables: 13 % of own IL1 clusters dropped.
- The plain second-best option (inner top or second) costs about 90 multiplications and 10-13 clocks and buys 0.4-1.1 µm
  in d0, 2-4 µm in z0 and 30-40 % in the 95 % width of prompt z0.
- The χ² tails that make 9.21 too low come mainly from the OT track's non-Gaussian errors, with a further share from
  bin averaging on tracks with 5-6 surfaces.

### The same form with H→ττ mixed into training, per sample

Training TTbar 1, 2, 3, 5, 7 + H→ττ 1, 2, 3; validation TTbar 8 + H→ττ 4; test TTbar 9, 10 and H→ττ 5. Every
forest and table re-derived from the training files only. Ladder-bit tables, inner top, second or skip. Core width ± error (95 %
width), µm [M]. H→ττ has 25 b/c daughters, so no b/c-daughter number there.

| ranker | choice | TTbar: b/c d0 | prompt z0 | displaced d0 | H→ττ: prompt z0 | displaced d0 | combined: b/c d0 | prompt z0 | displaced d0 |
|---|---|---|---|---|---|---|---|---|---|
| — | seedlessRefit as stored | 19.8 ± 0.7 | 89.4 ± 1.1 (1502) | 365 ± 49 | 92.0 ± 2.4 (1477) | 741 ± 132 | 19.8 ± 0.8 | 89.8 ± 1.1 (1492) | 418 ± 54 |
| 50 trees × depth 4 | top choice | 22.6 ± 1.4 | 92.2 ± 1.0 (1295) | 744 ± 76 | 96.1 ± 2.6 (1319) | 1494 ± 253 | 22.4 ± 1.3 | 92.9 ± 1.2 (1294) | 837 ± 76 |
| 50 trees × depth 4 | **price 100 † (also the pick of the rule that protects the prompt core)** | **21.5 ± 1.1** | **91.0 ± 1.0 (1050)** | **466 ± 48** | **94.3 ± 2.6 (1043)** | **948 ± 239** | **21.3 ± 1.1** | **91.5 ± 1.2 (1047)** | **533 ± 51** |
| 50 trees × depth 4 | price 16 (pick of the sum-of-three rule) | 22.8 ± 1.2 | 99.8 ± 1.4 (1723) | 459 ± 51 | 102.4 ± 3.1 (1654) | 767 ± 219 | 22.7 ± 1.2 | 100.3 ± 1.5 (1714) | 506 ± 54 |
| 50 trees × depth 4 | model's 9.21 | 25.5 ± 1.5 | 112.8 ± 1.6 (1847) | 449 ± 51 | 119.2 ± 4.4 (1836) | 752 ± 203 | 25.3 ± 1.5 | 113.9 ± 1.8 (1843) | 488 ± 52 |
| 20 trees × depth 3 | price 100 † | 22.7 ± 1.2 | 94.3 ± 1.2 (1912) | 561 ± 63 | 96.6 ± 2.5 (1754) | 1005 ± 244 | 22.4 ± 1.2 | 94.6 ± 1.2 (1876) | 631 ± 57 |
| 20 trees × depth 3 | price 16 | 23.9 ± 1.3 | 105.1 ± 1.7 (2600) | 484 ± 63 | 107.7 ± 3.7 (2448) | 773 ± 208 | 23.8 ± 1.3 | 105.7 ± 1.7 (2612) | 542 ± 62 |

- **Mixing does not change the TTbar numbers** (largest change 0.8 ± 0.7 µm; forests on TTbar only against mixed,
  same test tracks).
- **The form carries over to H→ττ for the prompt core and for the rankers:** prompt z0 1.03 × seedlessRefit there
  (1.02 × on TTbar), IL1 top-1 0.947 (0.946 on TTbar), with forests and tables that never saw H→ττ 5.
- **Displaced tracks are unresolved on H→ττ:** 948 ± 239 against seedlessRefit's 741 ± 132 µm (720 tracks).
- **Ejection price.** The rule that protects the prompt core finds no price below 100 that keeps prompt z0 within
  one paired error (already +0.4 ± 0.2 µm at 75), so it returns 100. The sum-of-three rule returns 16 again, and
  again it trades 8-9 µm of prompt z0 for little. **The data do not support moving away from 100**; an in-between
  value is a choice of how much prompt z0 to pay for displaced tracks (table in the section).
- H→ττ 7 and 8 are untouched; TTbar 4 and 6 never read.

### All forms studied

**The question:** can boosted decision trees replace the Kalman-filter refit (seedlessRefit) for the track
parameters, and at what size.

**The answer:** not by regressing the parameters, but yes, nearly, by letting small forests choose the clusters and a
fixed-coefficient linear fit compute the parameters, best in two steps.

| form, measured on the test files (core width, µm) | b/c-daughter d0 | prompt z0 | displaced d0 | scoring or regression forests, share of a VU13P (12 LUTs per trained node) [E] | multiplications per pipeline [E] | latency [E] |
|---|---|---|---|---|---|---|
| OT track as it is | 347 ± 15 | 2302 ± 22 | 953 ± 38 | | | |
| seedlessRefit as stored | 20 ± 1 | 89 ± 1 | 365 ± 49 | — | (Kalman arithmetic) | 1.5-2.8 µs |
| target: 1.5 × seedlessRefit | 30 | 134 | | | | |
| **A. one-step tree regression**, best size inside the 5-output budget (100 trees of depth 6) | 212 ± 12 | 639 ± 9 | about 1000 | 5 forests × 2 pipelines: 17 % | 0 | 0.20-0.28 µs |
| **C. ranking + linear fit, one stage**, ranker 20 trees × depth 3, top or second on the 3 closest-scored surfaces (8) † | 37 ± 4 | 126 ± 2 | 1091 ± 74 | 45 % | 1,280 | 0.36-0.43 µs |
| C. the same, ranker 50 trees × depth 4, top or second on the 3 closest-scored surfaces (8) † | 28 ± 2 | 106 ± 1 | 989 ± 73 | 212 % | 1,280 | 0.36-0.43 µs |
| **B. ranking + linear fit, two steps**, ranker 20 trees × depth 3, top on every surface † | 28 ± 2 | 110 ± 2 | 800 ± 63 | **9 %** | 175 | 0.46-0.55 µs |
| B. the same, ranker 50 trees × depth 4, top on every surface † | 26 ± 2 | 103 ± 2 | 670 ± 50 | **41 %** | 175 | 0.46-0.55 µs |
| B. the same, ranker 50 trees × depth 4, top, second or skip on the two least certain surfaces (9) † | 25 ± 1 | 101 ± 1 | 596 ± 44 | 41 % | about 1,400 | 0.54-0.63 µs |
| **B with a second-best option on the two innermost layers (follow-up 1)**, 50 trees × depth 4, 4 fits † | 25 ± 1 | 101 ± 2 | 654 ± 48 | 41 % (unchanged) | about 330 (shared terms) | 0.50-0.60 µs |
| the same with "no cluster" as a third option, 9 fits † | 25 ± 2 | 102 ± 2 | 620 ± 46 | 41 % | about 680 | 0.50-0.60 µs |
| **B with broken-line coefficients (follow-up 2)**: fixed tables with ladder groups, 50 trees × depth 4, top choice † | 22 ± 1 | 92 ± 1 | 735 ± 77 | 41 % | about 115 (one-pass fit) | 0.46-0.55 µs |
| the same fit per track, 9 fits with "no cluster" on the inner layers, price 100 † (coefficients per track: not a hardware form) | 20.5 ± 0.8 | 86 ± 1 | 485 ± 61 | 41 % | — | — |
| the same with the model's own leave-out rule (χ² + 9.21 per empty surface) | 22 ± 1 | 95 ± 1 | 399 ± 56 | 41 % | — | — |
| TRUTH-ONLY ceiling: the true own clusters into the regression-fitted fit (not a model) | 24 ± 1 | 96 ± 1 | 462 ± 34 | | | |
| TRUTH-ONLY ceiling with broken-line coefficients, per track / fixed tables with ladder groups | 19.5 ± 0.7 / 19.4 ± 0.7 | 81.5 ± 0.8 / 85.0 ± 0.9 | 193 ± 18 / 210 ± 19 | | | |

(B rows: outer slots IL3 8, IL4 4, ID3 8, ID4 4 and step-2 slots IL1 8, IL2 4, ID1 8, ID2 4. C rows: the ruled 236
slots. Test tracks: 1,429 b/c daughters, 33,506 prompt, 4,060 displaced.)

**Verdicts against the pre-declared lines.**
- **Part A: failure.** No size on the grid (depth 3-8, 100-2000 trees) comes within a factor 6 of seedlessRefit in
  either headline number. The d0 forest learns "prompt tracks have d0 = 0" and is worse than the OT track for
  displaced tracks; z0 fails because the own cluster is the nearest one on IL1 in only 53 % of crossings.
- **Part C: not met with top on every surface** (b/c-daughter d0 37 ± 4 or 32 ± 3 µm against 30), **met with top or second on the 3 or 4 closest-scored surfaces (8 or 16)** from the
  50 trees × depth 4 outward-aware ranker up (28 and 106 µm). The combinations are worth it (top or second on the 3 closest-scored surfaces (8) against top on every surface:
  −9 to −20 µm in d0, −14 to −39 µm in z0, paired errors 1-7 µm). The fit is not the limit: with the true clusters
  it is within 1.19 × and 1.08 × of seedlessRefit.
- **Part B: the declared success line is not met, because of the slot rule I declared; the form itself does what
  was hoped.**
  - Declared rule (slots that hold every cluster of the narrowed window in 98 % of crossings): IL1 128, IL2 32,
    ID1 32, ID2 32, which is no reduction; the 50 trees × depth 4 forests are then 239 % of a VU13P. Cost condition failed.
  - Resolution condition met: two steps are better than one stage with the same ranker (top or second on the 3 closest-scored surfaces (8): −3.2 ± 1.1 µm in d0,
    −6.6 ± 0.6 µm in z0).
  - **With 8 / 4 / 8 / 4 slots filled nearest first (not the declared rule) the resolution is the same and the depth
    50 trees × depth 4 ranker takes 41 % of a VU13P in the high-cost case.** With two steps top on every surface is enough.
  - The narrowed 98 % window halves the mean occupancy (IL1 38 → 19 clusters) but keeps a long tail, and 15 % of
    tracks have no outer cluster and keep the OT-only window.

**Follow-up 1 (second-best cluster on the two innermost layers, 4 fits, one kept).**
- It costs no ranker resources. With the per-surface contributions shared between the fits it costs about 150
  multiplications more than the top choice at the mean (250 against 99 for the final fit and its χ² values), 5-7
  comparators per inner surface, 3 for the final choice, and about 10-13 clocks.
- It buys 1.1-1.4 µm in b/c-daughter d0 and 1.4-3.0 µm in prompt z0 (paired errors 0.7 and 0.4-0.5), and 15-18 %
  in the 95 % width of prompt z0. It is equal to top or second on the 3 closest-scored surfaces (8) in d0 and 1.5-2.4 µm behind it in z0.
- With "no cluster" as a third option (9 fits, about 600 multiplications) displaced tracks go from 670 to 620 µm
  (50 trees × depth 4) and from 800 to 625 µm (20 trees × depth 3).
- Two options on all four layers was costed, not measured: 120 forests per pipeline instead of 48, because each
  outer hypothesis needs its own step-2 ranker instance.

**Follow-up 2 (broken-line fit coefficients from first principles).**
- **There was a gap in the fit and it closes.** With the true clusters the broken-line fit gives 19.5 µm and 81.5 µm
  (regression-fitted: 23.5 and 96.2; seedlessRefit 19.8 and 89.4) and 193 µm for displaced tracks (462).
- **The cause is geometry, not the suspects on the list:** the clusters of a barrel layer sit at radii up to 30 %
  apart. Finer pT bins, the OT covariance per track and the angles each change nothing. Fixed coefficient tables
  with one ladder bit per barrel layer keep the gain (19.4 and 85.0 µm); in the present bins they do not (22.1 and
  94.6).
- **With the ranker's top choice** (two steps, 50 trees × depth 4) the fixed ladder-group tables give 22 µm and 92 µm, 1.11 ×
  and 1.03 × seedlessRefit, with a one-pass fit (fewer multiplications than now).
- **Displaced tracks need the ejection.** The top choice alone gets worse with the sharper fit (+61 to +180 µm). With
  "no cluster" as an option and the broken-line χ² (per-track coefficients): 485 µm at the frozen price of 100, with
  20.5 µm and 85.6 µm in the headlines; 399 µm with the model's own rule (χ² + 9.21 per empty surface), which
  however drops 7 % of own clusters instead of the 1 % it should and costs 9 µm in prompt z0.
- Verdicts against the declared tests: "closes part of the gap" met, "closes the gap" met (at the ceiling), "helps
  displaced tracks" not met as declared (ceiling yes, top choice no), "statistical rule better than the fixed price"
  met as declared.

**What limits each form.**
- A: trees cannot pick one cluster among many and combine layers linearly at the same time.
- C in one stage: the 236 scoring forests (cost), and IL1 picking forward.
- B: what is left to seedlessRefit is mostly the fixed-coefficient fit itself (ceiling 24 and 96 µm against 20 and
  89), the 95 % tails (prompt z0 2,100 µm against 1,500), and displaced tracks (600-800 µm against 365).

**Caveats that apply to every number.** 800 events (500 for training). The angles are placeholders and matter to
the rankers (one stage, IL1 top-1: 91.8 % with, 83.0 % without): no detector conclusion. Slot inputs are
global-frame differences, not module-local ones. LUTs, multiplications and latencies are desk estimates. The †
settings were not chosen blind to the test files. **Machine rule broken once: 11 depth-8 trainings of Part A
exceeded 1.5 GB (1.65-1.99 GB); since then every job ran under a 1.4 GB kill guard, which stopped one job.**

**Choices for the physicist** (details in "Choices for the physicist" near the end): step 1 as ranker and fit
(done here, the coordinator's choice) or as the tree regression of the task text (one-line comparison: 1.6 times
wider in z0); ranker size 20 trees × depth 3 (9 % of the device, 28 and 110 µm) or 50 trees × depth 4 (41 %, 26 and 103 µm); top on every surface or the
top, second or skip on the two least certain surfaces (9) (displaced tracks 670 → 596 µm for 8 times the multiplications); whether 0.10-0.13 µs
for the second stage is acceptable.

## Answer first, in detail (Parts C and A; Part B is in the summary and its own sections)

### Part C, the ranking form (trees choose the clusters, a fixed-coefficient linear fit gives the parameters)

1. **It works where the one-step form failed, by a factor 6-8, and the fit is not what limits it.** [M], test files:

   | core width [µm] | b/c-daughter d0 | prompt z0 | displaced d0 |
   |---|---|---|---|
   | seedlessRefit as stored | 20 ± 1 | 89 ± 1 | 365 ± 49 |
   | target (1.5 × seedlessRefit) | 30 | 134 | — |
   | **TRUTH-ONLY ceiling** (true own clusters into the same fit; not a model) | 24 ± 1 | 96 ± 1 | 462 ± 34 |
   | ranker 20 trees × depth 3 (outward-aware), top on every surface | 57 ± 9 | 165 ± 3 | 1128 ± 70 |
   | the same, top or second on the 3 closest-scored surfaces (8) / top or second on the 4 closest-scored surfaces (16) | 37 ± 4 / 36 ± 3 | 126 ± 2 / 124 ± 2 | 1091 ± 74 / 1067 ± 77 |
   | the same, 9 combinations that may leave a surface without a cluster | 32 ± 3 | 124 ± 2 | 699 ± 47 |
   | ranker 50 trees × depth 4 (outward-aware), top on every surface | 37 ± 4 | 120 ± 2 | 1089 ± 73 |
   | the same, top or second on the 3 closest-scored surfaces (8) / top or second on the 4 closest-scored surfaces (16) | 28 ± 2 / 28 ± 2 | 106 ± 2 / 105 ± 2 | 989 ± 73 / 984 ± 73 |
   | the same, 9 combinations that may leave a surface without a cluster | 28 ± 2 | 107 ± 2 | 679 ± 46 |
   | best one-step size inside the 5-output budget (Part A) | 212 ± 12 | 639 ± 9 | about 1000 |

   - The fixed-coefficient fit with the true clusters is within 1.19 × (d0) and 1.08 × (z0) of seedlessRefit. Tree
     step size does not limit this form.
   - What is left is the selection: every wrong or missing cluster costs resolution.
2. **Verdict by the pre-declared criterion: not met with top on every surface; met with top or second on the 3 or 4 closest-scored surfaces (8 or 16).**
   - Top on every surface: prompt z0 passes from the 50 trees × depth 4 ranker up (120 µm ≤ 134). b/c-daughter d0 does not: 37 ± 4 µm
     (50 trees × depth 4) and 32 ± 3 µm (200 trees of depth 6) against 30.
   - Top or second on the 3 closest-scored surfaces (8): both pass for the outward-aware rankers of 50 trees × depth 4 and larger (28 µm and 106 µm).
   - **Combinations are worth it** by the declared test: top or second on the 3 closest-scored surfaces (8) against top on every surface lowers b/c-daughter d0 by 9-20 µm (paired
     error 3-7), prompt z0 by 14-39 µm (paired error 1-2), and the 95 % width of prompt z0 by 2,200-2,400 µm.
     top or second on the 4 closest-scored surfaces (16) adds 0-2 µm over top or second on the 3 closest-scored surfaces (8).
3. **The ranker, read against "nearest" and against seedlessRefit** (IL1, all |η|; share of crossings with an own
   cluster where the choice is that cluster) [M]:
   - nearest cluster 53.0 %; seedlessRefit's attached cluster 92.4 %; own cluster in the slots (ceiling) 98.2 %;
   - slot-only ranker: 79.9 % (20 trees × depth 3), 89.7 % (50 trees × depth 4), 92.0 % (200 trees × depth 6);
   - **outward-aware ranker: 86.1 % (20 trees × depth 3), 91.8 % (50 trees × depth 4), 94.2 % (200 trees × depth 6);** top-2: 93.0 %,
     96.1 %, 97.0 %.
   - "As good as seedlessRefit on IL1 at every |η| within 2 points": met by the outward-aware rankers of depth
     200 trees of depth 4 and 200 trees × depth 6; missed by 0.2 points in one |η| interval at 50 trees × depth 4; not met at 20 trees × depth 3 (4-9 points
     below).
4. **Consistency between layers is worth more than ranker size.** The outward-aware inputs (the nearest cluster of
   the next surface outward) lift IL1 top-1 by 2-6 points at equal size, and the b/c-daughter d0 with top on every surface from 227 to 57 µm
   (20 trees × depth 3) and from 91 to 37 µm (50 trees × depth 4). They need one more decision step (a minimum search on the
   outer surface).
5. **Hardware side, estimated: the scoring forests are the cost, not the fit.**
   - 236 slots each carry a forest. At 12 LUTs per trained node: 20 trees × depth 3 is 0.78M LUTs per processor (45 % of a
     VU13P); 50 trees × depth 4 is 3.7M (212 %); 200 trees × depth 6 is 37M. **Only 20 trees × depth 3 fits the high-cost case.** In the
     low-cost case 50 trees × depth 4 is about 0.93M (54 %) [E].
   - One fit (two passes) is about 97 multiplications and its χ² about 63, at the measured mean of 3.7 surfaces;
     top or second on the 3 closest-scored surfaces (8) is about 1,280 and top or second on the 4 closest-scored surfaces (16) about 2,560 multiplications per pipeline [E], i.e. 21 % and 42 % of the device's
     DSP slices for two pipelines.
   - So the configuration that fits today's high-cost assumptions is: outward-aware ranker 20 trees × depth 3, top or second on the 3 closest-scored surfaces (8) or the
     top, second or skip on the two least certain surfaces (9): **32-37 µm and 124-126 µm, i.e. 1.6-1.9 × and 1.4 × seedlessRefit.** The d0
     target (1.5 ×) is missed narrowly there.
6. **Displaced tracks are the weak class.** Only 43 % of them have an own cluster on IL1 and 24 % have none on any
   surface [M]. A ranker that always picks something gives 900-1100 µm (the OT track: 953). Letting a combination
   leave a surface empty brings 660-700 µm. The ceiling is 462 µm and seedlessRefit 365 µm.
7. **Angle inputs matter to the ranker in today's simulation** (IL1 top-1 at 50 trees × depth 4: 91.8 % with, 83.0 %
   without; prompt z0 at top on every surface: 120 against 157 µm). The angles are placeholders: no detector conclusion.

### Part A, the one-step form (the earlier, abandoned attempt; kept for the record)

1. **Part A fails by its pre-declared criterion, in both headline numbers and at every size trained.** [M]

   | on the test files (TTbar 9, 10) | b/c-hadron-daughter d0, core width [µm] | prompt z0, core width [µm] |
   |---|---|---|
   | OT track as it is | 347 ± 15 | 2302 ± 22 |
   | seedlessRefit as stored | 20 ± 1 | 89 ± 1 |
   | target (1.5 × seedlessRefit) | 30 | 134 |
   | best size inside the 5-output VU13P budget (100 trees × depth 6), nearest first | 212 ± 12 | 639 ± 9 |
   | best size of the whole grid (1000 trees of depth 8 for d0, 300 trees of depth 8 for z0), nearest first | 172 ± 10 | 597 ± 9 |
   | fisherTracks network, for scale (earlier study, inside a z0 window, not the same tracks) | 36 | 187 |

   - The trees are 9-13 times wider than seedlessRefit in b/c-daughter d0 and 7-9 times wider in prompt z0.
   - More trees barely help: from 100 to 2000 trees the widths change by 5-15 %. Depth helps a little more. No size
     on the grid is anywhere near the target, so the low-cost case of the hardware table would not rescue it either.
2. **The d0 regression mostly learns "prompt tracks have d0 = 0", not a measurement.** [M]
   - Prompt d0: 29-44 µm against seedlessRefit's 36 µm (better from about 300 trees up). b/c daughters: 172-254 µm. Displaced tracks
     (production radius above 1 mm): about 1000 µm, **worse than the OT track itself** (953 µm).
   - 32-73 % of all split nodes are on the OT inputs, and the OT d0 is the input with the most thresholds (up to 255,
     every available one). The forest is cancelling the OT d0.
   - A follow-up with training weights that flatten the true |d0| distribution (not part of the pre-declared grid)
     brings b/c daughters to 135-176 µm and makes prompt tracks 194-242 µm. Still 7 times seedlessRefit.
3. **z0 fails because the own cluster is often not where a tree can find it, and the fall-back needs a precise
   linear combination.**
   - On IL1 the own cluster is the nearest one in only 53 % of crossings (73 % at |η| < 0.1, 34-47 % at |η| ≥ 1.3);
     on IL2 82 %, IL3 94 %, IL4 97 % [M].
   - Central prompt z0: 121-160 µm against seedlessRefit's 37-46 µm (3-4 times). Forward (|η| ≥ 1.3): 660-2800 µm
     against 90-380 µm (7-9 times) [M].
4. **Sorting the slots is necessary for z0** [M]. Arrival order doubles the prompt-z0 width (1180-1520 µm against
   600-810 µm; difference 570-760 µm with a paired error of 14-19 µm). For b/c-daughter d0 the two orders are equal
   within errors at small sizes and differ by 20-47 µm (paired error 7-9 µm) at 1000 trees or depth 6-8.
5. **Slots: the ruled counts are enough when filled nearest first** [M]. The own cluster is in the slots for
   98.2-98.4 % of crossings on every surface (the 98 % window itself is the limit). Arrival order loses the own cluster
   on IL1 forward (84-94 % at |η| ≥ 1.3; 92.9 % overall). **ID1 with 128 slots is not needed:** 64 and 128 give the
   same 98.43 %.
6. **The trained trees are sparse at depth 6-8** [M]: 30-44 % of a full tree at depth 6, 13-21 % at depth 8, against
   60-91 % at depth 3-4. With 12 LUTs per trained node, one forest of depth 8 with 300 trees is 116-156k LUTs [E],
   6-8 times below the hardware table's full-tree figure (922k). That widens what fits, but no size reaches the target.
7. **More training events would help a little, not enough** [M]: 50 % → 100 % of the training tracks lowers the
   headline widths by 6-11 %.
8. **Angle inputs:** no significant effect on b/c-daughter d0; for prompt z0 the sign changes with depth (−29 to
   +29 µm). A number only; no detector conclusion.
9. **Machine rule broken, to be said plainly: 11 trainings (all at depth 8) peaked at 1.65-1.99 GB, above the 1.5 GB
   limit.** Details in "Resources".

## Pre-declared criteria and verdicts

Written to this file at 21:44 CST, before the first full training (21:44:37). Known at that time: the reference
numbers on the test files (no model involved), the slot rates, and three dry runs (5 events; one training file; five
files with 5 trees to size memory) whose validation core widths for d0 of all matched tracks were 68-140 µm.

**Part A.** A size is "inside the VU13P table" by the high-cost case of `HARDWARE_ESTIMATE.md` (12 LUTs per node of a
full tree, half the device, 2 pipelines): for 5 outputs depth 3 ≤ 900 trees, depth 4 ≤ 450, depth 6 ≤ 110, depth 8 ≤ 28;
for 2 outputs (d0 and z0 only) 2,250 / 1,125 / 280 / 70.

| criterion (as declared) | verdict | numbers [M] |
|---|---|---|
| Success: a grid size inside the 5-output budget, nearest first, reaches prompt z0 ≤ 134 µm AND b/c-daughter d0 ≤ 30 µm | **not met** | best inside: 639 µm and 212 µm |
| Success for d0 and z0 only: the same inside the 2-output budget | **not met** | best inside: 639 µm; 206 µm (1000 trees of depth 4) |
| Partial: reached only by a grid size outside both | **not met** | best anywhere: 597 µm and 172 µm |
| **Failure: no grid size reaches both** | **this is the outcome** | |
| Sorting "matters" if arrival order is worse by more than twice the paired error in either headline | **matters** | z0: +567 to +758 µm (± 14-19); d0: +19 to +47 µm (± 7-9) from 1000 trees or depth 6 up |
| More events "would help" if 50 % → 100 % lowers a headline width by more than 5 % | **would help, by 6-11 %** | far short of the factor 7-10 missing |
| Angles: a number only | reported | no detector conclusion |

**Part B, first form (as in the task text; declared with Part A, later replaced by the form below).** Success: at equal total trees (step 1's five forests plus step 2's forests
equal to the one-step total) the two-step form is better than the one-step form in both headline core widths by more
than twice the paired error, AND the narrower window on IL1 needs at most 8 slots to hold every cluster in 98 % of
crossings. Failure otherwise, reported per condition.

**Part C (ranking form), declared before any Part C code was run.** The combination variant is fixed in the shape the physicist asked for: from
the per-surface ranked clusters, up to N combinations across the surfaces, each fitted with the fixed-coefficient
linear step (N fits in parallel in hardware), one kept by a final ranking; top on every surface (1), top or second on the 3 closest-scored surfaces (8) and top or second on the 4 closest-scored surfaces (16).
- Success of the form: with top on every surface (the top-ranked cluster on every surface) both headline core widths are within
  1.5 × seedlessRefit's.
- Ranking "as good as seedlessRefit": the top-ranked cluster is the own one at least as often as seedlessRefit's
  attached cluster is, within 2 percentage points, on IL1 at every |η| benchmark.
- Top or second on the 3 or 4 closest-scored surfaces (8 or 16) "are worth it" if they lower a headline core width or 95 % width by more than twice the paired error
  against top on every surface.
- "Precision not limited by tree step size" shows if the form's core widths are below those of the best one-step size
  inside the 5-output budget (212 µm and 639 µm).
- To be reported per N: how often the kept combination has the own cluster on every surface and on IL1; the resolution
  table; the multiplications (N × the linear step); and each decision step by name (per-surface top-k; choosing the N
  combinations; the final choice).

**Part B in the coordinator's form, declared at 23:37 CST before any Part B code was run.** Step 1 is the Part C
outward-aware ranker plus the fixed-coefficient fit on IL3, IL4, ID3, ID4 (top-ranked cluster, top on every surface); its estimate
is projected to IL1, IL2, ID1, ID2; a narrowed 98 % window is sized there; step 2 ranks the clusters of that window
and the fit runs over all surfaces. (The form in the task text, a tree regression as step 1, is replaced; the first
of the two conditions declared for it above, "better than the one-step form at equal total trees", no longer
applies. The second, "IL1 needs at most 8 slots to hold every cluster in 98 % of crossings", is still reported.)
- Settings fixed now and not retuned: score threshold 0.1 in both steps; leave-out price 100; step-2 slot counts =
  the smallest powers of two that hold every cluster of the narrowed window in at least 98 % of the crossings of that
  surface (all |η| together).
- **Success:** with those slot counts, the 50 trees × depth 4 ranker in both steps fits the high-cost VU13P case (all
  scoring forests of both pipelines within 864,000 LUTs at 12 LUTs per trained split node), AND its top or second on the 3 closest-scored surfaces (8) result is
  not worse than Part C's top or second on the 3 closest-scored surfaces (8) with the same ranker by more than twice the paired error, in b/c-daughter d0 and in
  prompt z0.
- **Partial:** the resolution condition holds but the cost condition holds only for the 20 trees × depth 3 ranker or only
  in the low-cost case.
- **Failure:** the resolution is worse than Part C's by more than twice the paired error.

**Follow-up 2 (broken-line fit coefficients), declared 2026-11-22 05:36 CST, before any of it was run.** Reference:
the regression-fitted coefficients of Part C on the same tracks.
- "Closes part of the gap": with the TRUE own clusters (TRUTH-ONLY ceiling), the core width of b/c-daughter d0 or
  of prompt z0 improves by more than twice the paired error, and the other does not get worse by more than twice
  its paired error. Reference values: 24 ± 1 and 96 ± 1 µm; seedlessRefit 20 and 89 µm.
- "Closes the gap": the ceiling is within twice the paired error of seedlessRefit in both.
- "Helps displaced tracks": displaced d0 improves by more than twice the paired error, both at the ceiling and with
  the two-step ranker's top choice (references 462 ± 34 µm, and 670 ± 50 or 800 ± 63 µm).
- "The statistical leave-out rule is better than the fixed price": in the inner top, second or skip case displaced d0 improves by
  more than twice the paired error against the price of 100, with neither headline number worse by more than twice
  its paired error.
- The statistical leave-out rule, fixed at 05:43 CST before it was run: keep the combination with the lowest
  χ² + 9.21 × (surfaces left empty). 9.21 is the 99 % point of a χ² with 2 degrees of freedom: a true cluster raises
  the χ² by more than that in 1 % of cases if the model is right. No tuning.
- Each contribution (finer 1/pT weighting, the angles, the OT prior, no population prior) is reported as its own
  step. The angles are placeholders: their contribution is machinery, no detector conclusion.

**Ejection price "in between" (the physicist's ruling), rule fixed 2026-11-22 06:02 CST, before the full run and
before any test-file number at such a price existed.** Among the scanned prices strictly between 9.21 and 100 (12,
16, 20, 30, 50, 75), take the one that minimises, on the validation file (TTbar 8) only, the sum of the three core
widths (b/c-daughter d0, prompt z0, displaced d0), each divided by seedlessRefit's on that file. Fit: fixed
broken-line tables with the ladder bit; inner top, second or skip. The test files are then quoted once at that price. (Seen
before fixing the rule: one short run with coefficients from a single training file, whose validation scan had its
minimum at 100.)

**Mixed retraining with H→ττ files, stated 2026-11-22 06:10 CST before any mixed training.**
- File roles (the coordinator's choice): training TTbar 1, 2, 3, 5, 7 + H→ττ 1, 2, 3; validation TTbar 8 + H→ττ 4;
  test TTbar 9, 10 + H→ττ 5. H→ττ 7 and 8 are opened by no script of the mixed run. TTbar 4 and 6 never read.
- Every model of the mixed run is derived from the training files only: scoring forests of both steps, narrowed
  windows, the fitted OT prior and measurement errors, the regression-fitted and the broken-line coefficient tables.
  H→ττ 4 and 5, which earlier contributed to coefficient tables, contribute to none of them.
- Ejection price, two rules, both applied on the mixed validation set (TTbar 8 + H→ττ 4 together), fixed ladder-bit
  tables, inner top, second or skip, scan 9.21, 12, 16, 20, 30, 50, 75, 100, 150, 200:
  - **Rule 1 (unchanged):** among 12-75, the price with the smallest sum of the three core widths (b/c-daughter d0,
    prompt z0, displaced d0), each divided by seedlessRefit's on the same tracks.
  - **Rule 2 (protects the prompt core):** the lowest scanned price at which the core widths of prompt z0 AND of
    b/c-daughter d0 are each within one paired event-bootstrap error of their values at price 100 (the paired error
    is that of the difference to price 100, 200 replicas over the validation events). If no price below 100
    qualifies, the pick is 100 and the data do not support moving.
  - The test samples are quoted once, for 100, 9.21 and the two picks.
- "Mixing changes the TTbar numbers" if, on the TTbar test tracks, a headline core width with mixed training differs
  from the TTbar-only chain by more than twice the paired error.

Part B verdicts [M], against the line declared at 23:37:

| condition (as declared) | verdict | numbers |
|---|---|---|
| slot counts by the declared rule (every cluster of the narrowed window in at least 98 % of crossings) | IL1 128, IL2 32, ID1 32, ID2 32 | 98 % points: 127, 31, 23, 18 clusters |
| cost: 50 trees × depth 4 forests of both steps within 864k LUTs (high-cost case) with those slots | **not met** | 4,134k LUTs (239 % of a VU13P); 20 trees × depth 3: 888k (51 %); 50 trees × depth 4 in the low-cost case: 1,053k (61 %) |
| resolution: top or second on the 3 closest-scored surfaces (8) not worse than Part C's top or second on the 3 closest-scored surfaces (8) by more than twice the paired error | **met (it is better)** | b/c-daughter d0 −3.2 ± 1.1 µm, prompt z0 −6.6 ± 0.6 µm |
| **Success / Partial / Failure as declared** | **none applies cleanly: not Success (cost), not Partial (neither fallback fits with the rule's slots), not Failure (resolution holds)** | |
| outside the declared rule: 8 / 4 / 8 / 4 slots in both steps, nearest first | cost met, resolution met | 710k LUTs (41 %); −3.4 ± 1.1 and −6.2 ± 0.6 µm against Part C |
| first-form condition "IL1 at most 8 slots hold every cluster in 98 % of crossings" | **not met** | 8 slots hold every cluster in 56 % of crossings |

Part C verdicts [M]:

| criterion (as declared) | verdict | numbers |
|---|---|---|
| Success of the form: top on every surface within 1.5 × seedlessRefit in both headlines (30 µm, 134 µm) | **not met** (z0 yes, d0 no) | best top on every surface: 32 ± 3 µm and 109 ± 2 µm (200 trees × depth 6); 37 ± 4 and 120 ± 2 (50 trees × depth 4); 57 ± 9 and 165 ± 3 (20 trees × depth 3) |
| the same with top or second on the 3 closest-scored surfaces (8) (not the declared success test) | met from 50 trees × depth 4 up | 28 ± 2 and 106 ± 2; 20 trees × depth 3: 37 ± 4 and 126 ± 2 (d0 not met) |
| Ranking as good as seedlessRefit on IL1 at every \|η\| within 2 points | **met at 200 trees × depth 4 and 200 trees × depth 6 (outward-aware); not at 50 trees × depth 4 (−2.2 points at \|η\| 1.7-1.9) or 20 trees × depth 3** | table below |
| top or second on the 3 or 4 closest-scored surfaces (8 or 16) worth it (more than twice the paired error) | **worth it** | d0 −9.4 ± 2.8, z0 −14.3 ± 0.9 µm at 50 trees × depth 4; larger for smaller rankers; top or second on the 4 closest-scored surfaces (16) over top or second on the 3 closest-scored surfaces (8): 0-2 µm |
| Precision not limited by tree step size (below 212 µm and 639 µm) | **shows** | 26-57 µm and 100-165 µm; ceiling 24 and 96 |

## Part A: what was done (the earlier, abandoned attempt; kept for the record)

> **Files deleted 2026-11-26 21:24 CST with the physicist's word:** the Part A training matrices (`tables/X_near_*`, `X_arr_*`; `cache_x.py` rebuilds them from the per-file tables) and all Part A forests except `d0_near_ang1_d8_n1000_lr0.1_huber_slope3`, `z0_near_ang1_d8_n300_lr0.3_huber_slope10`, `d0_near_ang1_d6_n1000_lr0.1_huber_slope3` and `z0_near_ang1_d6_n1000_lr0.1_huber_slope10` (the depth-6 forests hold the in-budget 100-tree size as their first 100 trees). The test predictions `eval/pred_*` are kept. List: `~/smartpixels/.agent-work/sp-review-2026-10/deleted_2026-11-26_direct_regression_bdt.txt`.


**Events and split (by file).** TTbar files 4 and 6 were never read (`nano_path` refuses them).

| role | files | events | tracks | matched tracks |
|---|---|---|---|---|
| training | TTbar 1, 2, 3, 5, 7 | 500 | 92,927 | 91,533 |
| validation (every choice) | TTbar 8 | 100 | 18,809 | — |
| test (no choice) | TTbar 9, 10 | 200 | 38,177 | 37,566 |

- H→ττ input tables were built (7 files) but **not used**: adding 5 files to the training would exceed the memory
  limit (see "Choices").
- The windows of `windows.json` were sized on TTbar 1, 2, 3, 5, all training files here.

**Matching.** "Matched" = `L1TTrack_tpIdx ≥ 0` (the TTTrackAssociationMap particle, non-null when at most one stub is
from another particle). Training uses matched tracks only; 98.5 % of tracks are matched [M].

**Classes.** Prompt: production radius ≤ 1 mm. Displaced: production radius > 1 mm. b/c-hadron daughters: a b or c
hadron among the generator ancestors. These are the earlier study's definitions; no z0 window is applied here.

**Inputs (966 per track).**
- OT track, 22 inputs: 1/R, φ0, tan λ, z0, d0; the five covariance diagonal terms; the three reduced χ² terms; stub
  count; the 7 hit-pattern bits; the OT track-quality score.
- Slots, 236 × 4 = 944 inputs: IL1 64, IL2 32, IL3 16, IL4 4, ID1 64, ID2 32, ID3 16, ID4 8.
  - Per slot four differences against the OT-only projection: r·Δφ; Δz (barrel) or Δr (discs); the cluster's
    cot θ minus the track's tan λ; the cluster's direction azimuth minus the track's direction azimuth at that radius.
  - **These are the global-frame equivalents of local x, y, α, β**, taken from the occupancy study's projection
    code. The module-local projection of an arbitrary cluster is not available in Python.
  - Empty slot: −1e9 in all four, as a value (always the low side of a split). No "has an angle" flag.
  - No normalised copies of the differences (not tried).
- Window: the 98 % OT-only rectangle of the occupancy study, unchanged.
- Fill orders: **nearest first** by √((r·Δφ/s_u)² + (Δz/s_v)²), with s_u, s_v the parametrised 68 % widths of
  `windows.json` (functions of the OT track's pT and |η| only); **arrival order** = the cluster table's order.
- Decisions across clusters: nearest-first filling is one (a sorting network, with 2 multiplications per candidate
  for this distance, or none if the larger of the two scaled differences is used instead; not compared). Arrival-order
  filling is none.

**Truth-leak screen.** Every input column passed `common.guard_inputs`: no "TRUTH-ONLY" in the title, no truth-like
name (tp*, gen*, genuine, ...), only the `L1TTrack_` and `L1TSmartPixelsCluster_` tables. The list with titles is in
`/Volumes/WDMac/smartpixels_scratch/direct_regression_bdt/tables/input_titles.json`. Truth is used only for the
targets, the own-cluster label, the track classes, the evaluation, and (in the follow-up of item 2) a training weight.

**Targets.** Truth minus OT for d0, z0, 1/R, φ0 and tan λ, one forest per output.

**Training.** xgboost 3.3, histogram method, 256 bins per input, 3 threads; minimum summed weight per leaf 20; each
tree on a random 80 % of the tracks.
- **Loss: pseudo-Huber.** Squared loss gave 105-111 µm against 57-62 µm for d0 of all matched tracks on the
  validation file at depth 4 [M]: the target has millimetre-to-centimetre tails (displaced tracks, the OT z0 tail)
  that squared loss chases at the expense of the core.
- Huber slope, chosen on the validation file with 300 trees of depth 4: 300 µm for d0, 1 mm for z0; twice the
  target's core width for the other three.
- Learning rate: per size the better of 0.3 (trained to 300 trees) and 0.1 (trained to 2000 trees at depth 3-4, 1000
  at depth 6-8) on the validation file. A size with fewer trees is the first n trees of the same forest.
- Grid: depth 3, 4, 6, 8 × trees 100, 300, 1000, and 2000 at depth 3-4.

**Evaluation.** Core width = half the 16-84 % interval and 95 % width = half the 2.5-97.5 % interval of (estimate −
truth), on all test tracks of the class. Errors: bootstrap over the 200 test events, 200 replicas; "paired" = error
of a difference on the same resampled events. The OT track and seedlessRefit (`L1TSmartPixelsTrack`, 1:1 with
`L1TTrack`; refit performed on 99.86 % of tracks, the rest are copies of the OT track) are evaluated on the same tracks.

## Part A: results (the earlier, abandoned attempt; kept for the record)

### Slots [M]

Full table: `tables_slots_and_reference.md`.

| surface (slots) | own cluster in the 98 % window | in the slots, nearest first | in the slots, arrival order | window holds more clusters than slots | own cluster is the nearest |
|---|---|---|---|---|---|
| IL1 (64) | 98.38 % | 98.29 % | 92.91 % | 19.3 % of crossings | 53.1 % |
| IL2 (32) | 98.35 % | 98.35 % | 97.88 % | 2.6 % | 81.9 % |
| IL3 (16) | 98.35 % | 98.35 % | 98.33 % | 0.1 % | 94.1 % |
| IL4 (4) | 98.38 % | 98.38 % | 98.32 % | 0.3 % | 97.0 % |
| ID1 (64) | 98.43 % | 98.43 % | 98.43 % | 0.1 % | 79.1 % |
| ID2 (32) | 98.38 % | 98.37 % | 98.38 % | 2.0 % | 83.2 % |
| ID3 (16) | 98.34 % | 98.31 % | 98.31 % | 3.0 % | 87.7 % |
| ID4 (8) | 98.35 % | 98.31 % | 98.26 % | 6.6 % | 91.5 % |

- IL1 at |η| 1.3-1.5: the window holds more than 64 clusters in 50 % of crossings; nearest-first filling still keeps
  the own cluster (98.20 % against 98.37 % in the window); arrival order keeps it in 84.4 %.
- Forward tracks do not lose at ID1 with 64 slots, so the 128-slot variant was not built.

### Resolution against size [M]

![core width against size](figures/part_a_core_width_vs_size.png)

([SVG](figures/part_a_core_width_vs_size.svg). x: trees per regressed output; y: core width in µm, logarithmic; solid
lines nearest first, dashed lines arrival order; horizontal lines: OT track, 1.5 × seedlessRefit, seedlessRefit.)

Nearest first, with angle inputs; core width ± error (95 % width), µm. All sizes and the arrival-order columns:
`tables_part_a.md`.

| depth | trees | fits the high-cost table for | b/c-daughter d0 | ratio to seedlessRefit | prompt z0 | ratio to seedlessRefit |
|---|---|---|---|---|---|---|
| — | OT track as it is | | 347 ± 15 (1174) | 17.5 | 2302 ± 22 (8352) | 25.7 |
| — | seedlessRefit as stored | | 20 ± 1 (673) | 1 | 89 ± 1 (1502) | 1 |
| 3 | 100 | 5 outputs | 254 ± 15 (1031) | 12.8 | 808 ± 12 (5234) | 9.0 |
| 3 | 300 | 5 outputs | 228 ± 15 (992) | 11.5 | 727 ± 10 (5033) | 8.1 |
| 3 | 1000 | 2 outputs | 222 ± 15 (869) | 11.2 | 708 ± 9 (4731) | 7.9 |
| 3 | 2000 | 2 outputs | 220 ± 14 (832) | 11.1 | 715 ± 10 (4670) | 8.0 |
| 4 | 100 | 5 outputs | 236 ± 13 (927) | 11.9 | 724 ± 10 (5204) | 8.1 |
| 4 | 300 | 5 outputs | 248 ± 17 (792) | 12.5 | 694 ± 11 (4747) | 7.8 |
| 4 | 1000 | 2 outputs | 206 ± 15 (769) | 10.4 | 685 ± 10 (4528) | 7.7 |
| 4 | 2000 | low-cost case only | 199 ± 12 (737) | 10.0 | 678 ± 10 (4497) | 7.6 |
| 6 | 100 | 5 outputs | 212 ± 12 (729) | 10.7 | 639 ± 9 (5067) | 7.2 |
| 6 | 300 | low-cost case only | 206 ± 12 (736) | 10.4 | 636 ± 10 (4733) | 7.1 |
| 6 | 1000 | low-cost case only | 190 ± 10 (725) | 9.6 | 635 ± 9 (4579) | 7.1 |
| 8 | 100 | low-cost case only | 184 ± 10 (688) | 9.3 | 600 ± 8 (5084) | 6.7 |
| 8 | 300 | low-cost case only | 179 ± 10 (700) | 9.0 | 597 ± 9 (4760) | 6.7 |
| 8 | 1000 | outside | 172 ± 10 (682) | 8.6 | 611 ± 9 (4657) | 6.8 |

Test tracks: 1,429 b/c-hadron daughters; 33,506 prompt.

### Per class of track [M]

Core width ± error (95 % width), µm. Sizes picked on the validation file.

| estimator | all matched (37,566) | prompt (33,506) | b/c-hadron daughters (1,429) | displaced (4,060) |
|---|---|---|---|---|
| **d0** OT track as it is | 627 ± 5 (1963) | 607 ± 4 (1638) | 347 ± 15 (1174) | 953 ± 38 (7895) |
| d0 seedlessRefit as stored | 39 ± 0 (1295) | 36 ± 0 (449) | 20 ± 1 (673) | 365 ± 49 (8481) |
| d0 300 trees of depth 3, nearest first | 44 ± 0 (1304) | 35 ± 0 (337) | 228 ± 15 (992) | 1138 ± 47 (7390) |
| d0 the same, arrival order | 40 ± 0 (1038) | 32 ± 0 (234) | 230 ± 15 (917) | 1132 ± 39 (6440) |
| d0 2000 trees of depth 3, nearest first | 37 ± 0 (977) | 29 ± 0 (198) | 220 ± 14 (832) | 1052 ± 44 (6401) |
| d0 100 trees × depth 4, nearest first, flat-|d0| weights | 229 ± 2 (1576) | 210 ± 2 (1186) | 135 ± 7 (888) | 591 ± 30 (5153) |
| **z0** OT track as it is | 2377 ± 22 (8890) | 2302 ± 22 (8352) | 1737 ± 100 (5949) | 3128 ± 85 (15417) |
| z0 seedlessRefit as stored | 101 ± 1 (4835) | 89 ± 1 (1502) | 48 ± 2 (1549) | 891 ± 113 (18765) |
| z0 100 trees × depth 6, nearest first | 727 ± 11 (6227) | 639 ± 9 (5067) | 376 ± 36 (3766) | 2147 ± 115 (15320) |
| z0 the same, arrival order | 1423 ± 22 (7933) | 1315 ± 21 (7230) | 925 ± 81 (4496) | 2569 ± 99 (13889) |
| z0 300 trees × depth 8, nearest first | 677 ± 11 (6022) | 597 ± 9 (4760) | 370 ± 31 (3669) | 2139 ± 114 (15119) |

- **The "all matched" and "prompt" d0 columns flatter the trees.** They equal or beat seedlessRefit there because
  89 % of the matched tracks are prompt, and for a prompt track "true d0 minus OT d0" is just minus the OT d0, which
  is an input. The same forest is worse than the OT track for displaced tracks.
- The flat-|d0| weights are weights 1 / (number of training tracks in the bin of true |d0|), 4 logarithmic bins per
  decade from 10 µm to 1 cm, ratio capped at 100. With them, more trees make b/c daughters worse (135 → 171 µm from
  100 to 2000 trees at depth 4): the heavily weighted tracks are few and the forest fits them. Full table in
  `tables_part_a.md`.

### Per |η| benchmark [M]

![core width against |eta|](figures/part_a_core_width_vs_eta.png)

([SVG](figures/part_a_core_width_vs_eta.svg). x: |η| benchmark intervals of the OT track; y: core width in µm,
logarithmic. The b/c-daughter panel has 45-162 tracks per point and none at |η| ≥ 2.3.)

**Legend caveat:** the sizes named in the legend are those of the two d0 panels. In the z0 panel the same colours
stand for depth 6 with 100 trees (inside both budgets; nearest first, and arrival order dashed) and depth 8 with 300
trees (whole grid).

Core width, µm:

| | \|η\| < 0.1 | 0.3-0.5 | 0.7-0.9 | 1.3-1.5 | 1.7-1.9 | 2.1-2.3 | \|η\| ≥ 2.3 |
|---|---|---|---|---|---|---|---|
| prompt z0, seedlessRefit | 46 ± 1 | 37 ± 1 | 45 ± 1 | 90 ± 2 | 159 ± 5 | 312 ± 8 | 379 ± 14 |
| prompt z0, 100 trees × depth 6, nearest first | 147 ± 5 | 159 ± 4 | 239 ± 7 | 746 ± 35 | 1527 ± 75 | 2131 ± 69 | 2790 ± 131 |
| prompt z0, 300 trees × depth 8, nearest first | 121 ± 4 | 140 ± 4 | 218 ± 6 | 660 ± 27 | 1452 ± 66 | 2010 ± 56 | 2478 ± 97 |
| prompt z0, 100 trees × depth 6, arrival order | 220 ± 7 | 253 ± 6 | 362 ± 9 | 1939 ± 55 | 2672 ± 66 | 4105 ± 127 | 5416 ± 170 |
| b/c-daughter d0, seedlessRefit | 14 ± 2 | 15 ± 2 | 21 ± 3 | 28 ± 61 | 20 ± 3 | 27 ± 10 | – |
| b/c-daughter d0, 2000 trees × depth 3, nearest first | 168 ± 33 | 153 ± 26 | 230 ± 40 | 347 ± 61 | 163 ± 39 | 294 ± 68 | – |
| b/c-daughter d0, tracks | 89 | 162 | 140 | 101 | 117 | 45 | 12 |

- The z0 loss against seedlessRefit grows from a factor 3 centrally to a factor 7-9 where the IL1 window holds 50-70
  clusters.
- Arrival order costs a factor 1.5 centrally and 2-2.6 forward.

### Size and sparsity of the trained forests [M; LUTs and clocks E]

One forest = one output in one pipeline. LUTs A = 12 × the split nodes actually trained. LUTs B = the hardware
document's 12 × 2^depth per tree. Clocks = depth + ⌈log2(trees)⌉ + 2 at 240 MHz. Nearest first; the arrival-order
forests are within 10 % for d0 and 10-35 % larger for z0. Every size: `tables_part_a.md`.

| output | depth | trees | split nodes | share of a full tree | distinct (input, threshold) pairs | inputs used, of 966 | LUTs A | LUTs B | clocks |
|---|---|---|---|---|---|---|---|---|---|
| d0 | 3 | 300 | 1,737 | 0.83 | 724 | 213 | 21k | 29k | 14 |
| d0 | 3 | 2000 | 11,683 | 0.83 | 4,489 | 607 | 140k | 192k | 16 |
| d0 | 4 | 300 | 2,719 | 0.60 | 1,177 | 281 | 33k | 58k | 15 |
| d0 | 4 | 1000 | 9,797 | 0.65 | 4,387 | 605 | 118k | 192k | 16 |
| d0 | 6 | 100 | 2,152 | 0.34 | 1,030 | 217 | 26k | 77k | 15 |
| d0 | 6 | 1000 | 21,673 | 0.34 | 10,746 | 750 | 260k | 768k | 18 |
| d0 | 8 | 300 | 9,642 | 0.13 | 5,014 | 596 | 116k | 922k | 19 |
| d0 | 8 | 1000 | 39,554 | 0.16 | 19,330 | 836 | 475k | 3,072k | 20 |
| z0 | 3 | 300 | 1,835 | 0.87 | 1,099 | 232 | 22k | 29k | 14 |
| z0 | 4 | 1000 | 9,705 | 0.65 | 5,554 | 711 | 116k | 192k | 16 |
| z0 | 6 | 100 | 2,800 | 0.44 | 1,801 | 331 | 34k | 77k | 15 |
| z0 | 6 | 1000 | 23,245 | 0.37 | 13,470 | 800 | 279k | 768k | 18 |
| z0 | 8 | 300 | 12,989 | 0.17 | 8,102 | 707 | 156k | 922k | 19 |
| z0 | 8 | 1000 | 44,082 | 0.17 | 23,295 | 836 | 529k | 3,072k | 20 |

- **Sparsity:** depth 3-4 trees are 60-91 % full, so the hardware table's full-tree figure holds within a factor
  1.1-1.7. Depth 6 trees are a third full, depth 8 trees a sixth: the full-tree figure overstates them 3 and 6-8
  times. The cause is partly the training setting (at least 20 units of weight per leaf).
- **Thresholds repeat:** distinct (input, threshold) pairs are 34-76 % of the split nodes, about half for most
  sizes, so about half of the comparators could be shared [E from M].
- **Thresholds per input are capped at 255 by the 256-bin histogram setting.** d0 uses 113-255 thresholds on the OT
  d0; z0 uses 91-226 on the Δz of the nearest cluster on IL1 or IL2. The hardware document estimated 290-700 steps
  per dominant input for 10 µm; this training could not have placed that many on one input. More bins were not tried
  (memory).
- **Where the split nodes are** (share of split nodes):

  | forest | OT inputs | IL1 | IL2-IL4 | discs | slot 0 | slot 1 | slots 2-7 | slots 8-63 |
  |---|---|---|---|---|---|---|---|---|
  | d0, nearest first, 300 trees × depth 3 | 0.62 | 0.11 | 0.05 | 0.24 | 0.23 | 0.02 | 0.04 | 0.08 |
  | d0, nearest first, 1000 trees × depth 8 | 0.32 | 0.34 | 0.07 | 0.28 | 0.17 | 0.06 | 0.16 | 0.30 |
  | d0, arrival order, 300 trees × depth 3 | 0.69 | 0.15 | 0.05 | 0.12 | 0.06 | 0.03 | 0.08 | 0.14 |
  | z0, nearest first, 300 trees × depth 3 | 0.20 | 0.21 | 0.25 | 0.34 | 0.59 | 0.06 | 0.05 | 0.09 |
  | z0, nearest first, 100 trees × depth 6 | 0.17 | 0.22 | 0.30 | 0.31 | 0.59 | 0.07 | 0.07 | 0.10 |
  | z0, nearest first, 1000 trees × depth 8 | 0.16 | 0.39 | 0.09 | 0.37 | 0.24 | 0.07 | 0.18 | 0.35 |
  | z0, arrival order, 300 trees × depth 3 | 0.16 | 0.24 | 0.14 | 0.45 | 0.13 | 0.10 | 0.23 | 0.39 |

  - With nearest-first filling, small forests live on slot 0 (59 % of the z0 nodes). Slots beyond the first eight
    take 8-10 % of the nodes of a small forest: most of the 236 slots are nearly unused by a forest that fits the
    budget. Large forests spread onto the far IL1 slots without a matching gain in resolution.
  - With arrival order, the nodes spread evenly over the slot positions, as expected of a model that is not
    permutation invariant.

### Learning curve [M]

![learning curve](figures/part_a_learning_curve.png)

([SVG](figures/part_a_learning_curve.svg). x: share of the training tracks, %; y: core width in µm, logarithmic.)

| nearest first, 1000 trees | 25 % | 50 % | 100 % (91,533 tracks) | 50 % → 100 % |
|---|---|---|---|---|
| b/c-daughter d0, depth 4 | 229 ± 18 | 232 ± 16 | 206 ± 15 | −11 % |
| b/c-daughter d0, depth 6 | 215 ± 12 | 203 ± 11 | 190 ± 10 | −7 % |
| prompt z0, depth 4 | 794 ± 11 | 730 ± 11 | 685 ± 10 | −6 % |
| prompt z0, depth 6 | 760 ± 11 | 680 ± 11 | 635 ± 9 | −7 % |
| prompt d0, depth 6 | 43 ± 1 | 42 ± 0 | 31 ± 0 | −26 % |

A doubling buys 6-11 % in the headline numbers. At that rate the missing factor 7-10 is not a matter of events [E].

### The other three parameters [M]

Nearest first, with angles; core width; prompt tracks.

| parameter | OT track | seedlessRefit | 300 trees × depth 3 | 1000 trees × depth 4 | 1000 trees × depth 8 |
|---|---|---|---|---|---|
| 1/R [10⁻⁵ / cm] | 8.23 ± 0.06 | 7.97 ± 0.07 | 5.30 ± 0.05 | 5.21 ± 0.05 | 5.16 ± 0.05 |
| φ0 [mrad] | 3.75 ± 0.03 | 1.18 ± 0.01 | 1.40 ± 0.01 | 1.22 ± 0.01 | 1.02 ± 0.01 |
| tan λ [10⁻³] | 8.13 ± 0.08 | 2.57 ± 0.03 | 6.12 ± 0.07 | 5.90 ± 0.07 | 5.83 ± 0.07 |

- 1/R and φ0 come out as good as or better than seedlessRefit for prompt tracks. Both are tied to d0 through the
  r-φ fit, so the "d0 = 0" knowledge of item 2 enters here too; this has not been separated.
- tan λ stays at 2.3 times seedlessRefit, in line with z0.

### Angle inputs [M]

Without the two angle differences per slot (494 inputs instead of 966), nearest first: b/c-daughter d0 changes by −8
to +14 µm (paired errors 4-11 µm), prompt z0 by −29 to +29 µm (paired errors 6-8 µm; better without angles at depth
3-4, worse at depth 6-8). The angles in today's simulation are placeholders; no detector conclusion.

## Part C: what was done

Same events, split, matching, classes, window and slots as Part A. Full tables: `tables_part_c.md` (resolution,
combinations, multiplications, per |η|, forest sizes) and `tables_part_c_rates.md` (own-cluster rates of every ranker).

**Step 1, ranking.** One scoring forest per surface, the same forest applied to every slot of that surface; its
output is "this cluster is the track's own" (logistic loss; label = TRUTH own-cluster flag; trained on the clusters in
the slots of the matched tracks of TTbar 1, 2, 3, 5, 7, at most 800,000 clusters per surface).
- **Slot-only inputs (27):** the slot's four differences, the 22 OT inputs, the number of clusters in the window.
- **Outward-aware inputs (32):** the same, plus, for the nearest cluster on the next surface outward that has a
  cluster: its r·Δφ and Δz (or Δr), the slot's r·Δφ and Δz minus those, and which surface it is.
  - "Next outward" follows the track: the crossed barrel layers in order, then the crossed discs.
  - I used the **nearest** outer cluster, not the top-ranked one. Top-ranked would chain the rankers of successive
    surfaces one after another; nearest keeps all surfaces parallel. The nearest cluster is the own one on 82-97 %
    of IL2-IL4 crossings.
- **The slot position is not an input.** So this ranker does not need sorted slots at all, only filled ones.
- Sizes: 20 trees × depth 3, 50 trees × depth 4, 200 trees × depth 4, 200 trees × depth 6 (no depth 8), each slot-only and outward-aware; 50 trees × depth 4
  also without the two angle differences.

**Step 2, fixed-coefficient linear fit.**
- Inputs: for each surface with a chosen cluster, its r·Δφ and its Δz (barrel) or Δr (discs) against the OT-only
  projection. No angles. **No OT parameter is a regressor**, so the fit cannot cancel the OT d0 as the Part A trees
  did; the d0 weighting question does not arise.
- Outputs: truth minus OT for all five parameters.
- Coefficients: ordinary least squares with one trimming pass, per bin of **|η| (26 bins of 0.1) × pT (2-3, 3-5,
  5-10, ≥ 10 GeV) × pattern of surfaces with a cluster**, on the TRUE own clusters of the training tracks (TTbar
  1, 2, 3, 5, 7 and H→ττ 1-5: 134,278 matched tracks; truth as label and target only).
  - 312 coefficient sets, 126 of them pooled over pT (a set needs at least 60 tracks and 6 per coefficient).
  - Fallbacks in order: the |η| bin with all pT pooled; the largest sub-pattern that has coefficients; the OT
    track unchanged (2-9 % of tracks, mostly tracks with no cluster).
  - Mirror in z: for η < 0 the barrel Δz and the z0 and tan λ corrections change sign, so one set serves both sides.
- **Two passes.** The clusters of one barrel layer sit at radii that differ by up to 30 % (IL1: 2.75-3.7 cm), so
  one coefficient per layer is not exact.
  - Pass 1: the plain fit, used for a first φ0 and tan λ correction.
  - Pass 2: a second fixed-coefficient fit on the differences plus, per surface, (cluster radius − the surface's
    median radius in the bin) × each of those two corrections.
  - With the true clusters, two passes against one: b/c-daughter d0 24 against 25 µm, prompt z0 96 against 103 µm.
- **Fit χ²:** (x − mean)ᵀ C⁻¹ (x − mean), with C the covariance of the own clusters' difference vector in the same
  bin and pattern (training tracks, trimmed once at the 98 % point). A fixed-coefficient quadratic form; it measures
  how consistent the chosen clusters are with each other and with the OT track.
- **Score threshold:** a surface is used only if its top score is at least t; t chosen per ranker on the validation
  file (0.1 for the outward-aware rankers, 0.2 for the slot-only ones).

**Combinations, in the shape asked for ("up to 8 or 16 combinations across layers, in parallel, with a final ranked
choice").**
- Top on every surface: the top-ranked cluster on every used surface.
- Top or second on the 3 closest-scored surfaces (8) / top or second on the 4 closest-scored surfaces (16): the top-2 clusters are varied on the 3 / 4 surfaces **where the two best scores are closest**; all
  2³ / 2⁴ combinations are fitted; the one with the lowest χ² is kept. **This rule for which combinations to form is
  my choice.**
- Added by me after seeing the displaced tracks: **top, second or skip on the two least certain surfaces (9 combinations).** On two surfaces
  (the one with the lowest top score, and of the others the one with the closest two scores) the options are
  top-ranked, second-ranked, or no cluster. The kept combination has the lowest χ² + price × (surfaces left out);
  price chosen on the validation file (100; 50 for the largest ranker).
- Not done: a small tree model as the final ranking.

**Decision steps, named (latency is the constraint).**

| step | what it is in hardware | needed for |
|---|---|---|
| nearest cluster of the outer surface | a minimum search (comparator tree, about 5-6 levels for 32-64 slots) | the outward-aware inputs only |
| top-ranked (and second) cluster per surface | a comparator tree over the slots' scores, about 6 levels for 64 slots | every variant |
| score threshold | one comparison per surface | every variant |
| choosing the 3 or 4 surfaces to vary | sorting 8 score margins (19 compare-exchanges, 6 levels) | top or second on the 3 or 4 closest-scored surfaces |
| lowest and next-lowest criteria for the leave-out variant | two minimum searches over 8 values | top, second or skip on the two least certain surfaces |
| the final choice | a minimum over N χ² values, 3-4 levels | more than one combination |

A rough chain by the hardware document's stage numbers [E]: projection 10-15, fetch 3-4, differences 2, slot
filling without sorting 5-7, outer nearest 6, scoring forest 10-12, top-2 6, choice of surfaces 6, two-pass fit and
χ² about 30, final choice 4, input and output 5-10: **about 87-102 clocks, 0.36-0.43 µs.** Not a firmware estimate.

## Part C: results

### Own-cluster rates [M]

![own-cluster rates](figures/part_c_own_cluster_rate.png)

([SVG](figures/part_c_own_cluster_rate.svg). x: |η| benchmark intervals; y: share of crossings of matched tracks with
an own cluster on the surface where the chosen cluster is that one. Panels: IL1, IL2, ID1.)

All |η|; denominator: crossings of matched test tracks that have an own cluster on the surface.

| surface | own in the slots (ceiling) | nearest is own | seedlessRefit's attached is own | slot-only 20 trees × depth 3: top-1 / top-2 | outward-aware 20 trees × depth 3 | slot-only 50 trees × depth 4 | outward-aware 50 trees × depth 4 | outward-aware 200 trees × depth 6 |
|---|---|---|---|---|---|---|---|---|
| IL1 | 0.982 | 0.530 | 0.924 | 0.799 / 0.917 | 0.861 / 0.930 | 0.897 / 0.960 | 0.918 / 0.961 | 0.942 / 0.970 |
| IL2 | 0.982 | 0.812 | 0.937 | 0.911 / 0.968 | 0.944 / 0.971 | 0.940 / 0.975 | 0.961 / 0.977 | 0.969 / 0.979 |
| IL3 | 0.982 | 0.937 | 0.959 | 0.961 / 0.981 | 0.974 / 0.981 | 0.969 / 0.981 | 0.977 / 0.981 | 0.978 / 0.982 |
| IL4 | 0.983 | 0.969 | 0.976 | 0.977 / 0.983 | 0.977 / 0.983 | 0.978 / 0.983 | 0.978 / 0.983 | 0.979 / 0.983 |
| ID1 | 0.983 | 0.793 | 0.920 | 0.835 / 0.915 | 0.908 / 0.942 | 0.887 / 0.943 | 0.936 / 0.959 | 0.944 / 0.965 |
| ID2 | 0.982 | 0.830 | 0.922 | 0.845 / 0.922 | 0.929 / 0.955 | 0.903 / 0.952 | 0.946 / 0.966 | 0.953 / 0.970 |
| ID3 | 0.981 | 0.878 | 0.926 | 0.891 / 0.953 | 0.944 / 0.968 | 0.920 / 0.963 | 0.955 / 0.972 | 0.959 / 0.973 |
| ID4 | 0.981 | 0.910 | 0.921 | 0.919 / 0.962 | 0.919 / 0.962 | 0.933 / 0.967 | 0.933 / 0.967 | 0.940 / 0.969 |

IL1 per |η| benchmark, top-1:

| | \|η\| < 0.1 | 0.3-0.5 | 0.7-0.9 | 1.3-1.5 | 1.7-1.9 | 2.1-2.3 | \|η\| ≥ 2.3 |
|---|---|---|---|---|---|---|---|
| crossings | 1,475 | 2,876 | 2,855 | 2,905 | 2,981 | 2,630 | 1,409 |
| nearest is own | 0.743 | 0.694 | 0.627 | 0.475 | 0.376 | 0.342 | 0.321 |
| seedlessRefit's attached is own | 0.961 | 0.956 | 0.949 | 0.900 | 0.910 | 0.886 | 0.887 |
| slot-only, 20 trees × depth 3 | 0.834 | 0.746 | 0.801 | 0.808 | 0.784 | 0.791 | 0.782 |
| outward-aware, 20 trees × depth 3 | 0.921 | 0.891 | 0.878 | 0.855 | 0.822 | 0.811 | 0.797 |
| slot-only, 50 trees × depth 4 | 0.918 | 0.894 | 0.895 | 0.890 | 0.886 | 0.889 | 0.890 |
| outward-aware, 50 trees × depth 4 | 0.955 | 0.938 | 0.930 | 0.912 | 0.888 | 0.885 | 0.879 |
| outward-aware, 200 trees × depth 4 | 0.966 | 0.956 | 0.940 | 0.922 | 0.903 | 0.893 | 0.891 |
| outward-aware, 200 trees × depth 6 | 0.967 | 0.962 | 0.949 | 0.936 | 0.920 | 0.911 | 0.911 |
| outward-aware, 50 trees × depth 4, top-2 | 0.976 | 0.970 | 0.968 | 0.955 | 0.954 | 0.941 | 0.952 |

- On IL3 and IL4 every ranker is at or above seedlessRefit; the top-2 reach the ceiling.
- On IL1 the outward-aware information is worth 2-15 points at 20 trees × depth 3, and between −1 and +4 points at depth
  50 trees × depth 4; it helps most centrally, where the outer layers are clean.
- ID4 and IL4 have no surface further out with these definitions, so both variants are the same there.
- Without angle inputs (50 trees × depth 4, outward-aware): IL1 0.830, IL2 0.946, ID1 0.932.
- In `tables_part_c_rates.md` the rankers carry their file names: `rk_base` = slot-only, `rk_out` = outward-aware,
  `_dD_nT` = depth D with T trees, `_ang0` = no angle inputs.

### Resolution [M]

![core widths of the ranking form](figures/part_c_core_widths.png)

([SVG](figures/part_c_core_widths.svg). x: core width in µm, logarithmic; one line per estimator; vertical lines:
seedlessRefit and 1.5 × seedlessRefit.)

Core width ± error, µm; 1,429 b/c daughters, 33,506 prompt, 4,060 displaced test tracks. 95 % widths and every
variant: `tables_part_c.md`.

| estimator | b/c-daughter d0 | ratio | prompt z0 | ratio | displaced d0 | prompt d0 |
|---|---|---|---|---|---|---|
| OT track as it is | 347 ± 15 | 17.5 | 2302 ± 22 | 25.7 | 953 ± 38 | 607 ± 4 |
| seedlessRefit as stored | 20 ± 1 | 1 | 89 ± 1 | 1 | 365 ± 49 | 36 ± 0 |
| **TRUTH-ONLY ceiling:** true own clusters, one-pass fit | 25 ± 1 | 1.28 | 103 ± 1 | 1.16 | 468 ± 33 | 44 ± 0 |
| **TRUTH-ONLY ceiling:** true own clusters, two-pass fit | 24 ± 1 | 1.19 | 96 ± 1 | 1.08 | 462 ± 34 | 40 ± 0 |
| nearest cluster on every surface (no ranker) | 336 ± 26 | 16.9 | 2117 ± 41 | 23.7 | 1381 ± 57 | 561 ± 10 |
| slot-only 20 trees × depth 3, top on every surface | 227 ± 25 | 11.4 | 323 ± 9 | 3.61 | 1186 ± 53 | 102 ± 2 |
| slot-only 20 trees × depth 3, top or second on the 4 closest-scored surfaces (16) | 51 ± 7 | 2.58 | 142 ± 2 | 1.58 | 1098 ± 58 | 54 ± 1 |
| outward-aware 20 trees × depth 3, top on every surface | 57 ± 9 | 2.89 | 165 ± 3 | 1.85 | 1128 ± 70 | 59 ± 1 |
| outward-aware 20 trees × depth 3, top or second on the 3 closest-scored surfaces (8) | 37 ± 4 | 1.89 | 126 ± 2 | 1.41 | 1091 ± 74 | 49 ± 1 |
| outward-aware 20 trees × depth 3, top or second on the 4 closest-scored surfaces (16) | 36 ± 3 | 1.83 | 124 ± 2 | 1.38 | 1067 ± 77 | 48 ± 1 |
| outward-aware 20 trees × depth 3, 9 with leave-out | 32 ± 3 | 1.62 | 124 ± 2 | 1.39 | 699 ± 47 | 49 ± 1 |
| slot-only 50 trees × depth 4, top on every surface | 91 ± 13 | 4.57 | 149 ± 3 | 1.66 | 1089 ± 61 | 54 ± 1 |
| slot-only 50 trees × depth 4, top or second on the 3 closest-scored surfaces (8) | 35 ± 3 | 1.77 | 110 ± 2 | 1.23 | 1005 ± 67 | 44 ± 0 |
| outward-aware 50 trees × depth 4, top on every surface | 37 ± 4 | 1.88 | 120 ± 2 | 1.35 | 1089 ± 73 | 47 ± 0 |
| outward-aware 50 trees × depth 4, top or second on the 3 closest-scored surfaces (8) | 28 ± 2 | 1.41 | 106 ± 1 | 1.19 | 989 ± 73 | 43 ± 0 |
| outward-aware 50 trees × depth 4, top or second on the 4 closest-scored surfaces (16) | 28 ± 2 | 1.40 | 105 ± 2 | 1.18 | 984 ± 73 | 43 ± 0 |
| outward-aware 50 trees × depth 4, 9 with leave-out | 28 ± 2 | 1.41 | 107 ± 2 | 1.20 | 679 ± 46 | 43 ± 0 |
| outward-aware 200 trees × depth 6, top on every surface | 32 ± 3 | 1.60 | 109 ± 2 | 1.22 | 1017 ± 67 | 44 ± 0 |
| outward-aware 200 trees × depth 6, top or second on the 3 closest-scored surfaces (8) | 26 ± 1 | 1.33 | 101 ± 1 | 1.13 | 921 ± 67 | 41 ± 0 |
| outward-aware 200 trees × depth 6, 9 with leave-out | 27 ± 2 | 1.35 | 103 ± 1 | 1.15 | 657 ± 45 | 42 ± 0 |
| outward-aware 50 trees × depth 4 without angle inputs, top on every surface | 42 ± 5 | 2.09 | 157 ± 3 | 1.75 | 1110 ± 56 | 55 ± 1 |
| outward-aware 50 trees × depth 4 without angle inputs, top or second on the 3 closest-scored surfaces (8) | 31 ± 2 | 1.54 | 122 ± 2 | 1.37 | 1048 ± 58 | 48 ± 0 |

- **Without a ranker the fit is useless** (nearest cluster: as wide as the OT track). The selection is the whole
  problem, as in Part A; here it has a tool.
- **Without the score threshold** top on every surface is 10-20 % wider for b/c daughters and prompt z0 and almost twice as wide for
  displaced tracks (1,700-2,000 µm).
- **Prompt d0 here is a measurement**, not the "d0 = 0" knowledge of the Part A trees: 43-49 µm against
  seedlessRefit's 36 µm, ceiling 40 µm.
- **95 % widths** are where the combinations help most: prompt z0 from 5,260 to 3,060 µm (outward-aware 50 trees × depth 4,
  top on every surface to top or second on the 3 closest-scored surfaces (8)); seedlessRefit 1,502 µm, ceiling 781 µm. The tails stay 2-4 times seedlessRefit's.

### Combinations against top on every surface [M]

Change of the core width, µm (paired error):

| ranker | variant | b/c-daughter d0 | prompt z0 | displaced d0 | own cluster kept on IL1 | on every surface |
|---|---|---|---|---|---|---|
| outward-aware 20 trees × depth 3 | top on every surface | — | — | — | 0.833 | 0.775 |
| | top or second on the 3 closest-scored surfaces (8) | −19.9 (± 6.5) | −39.4 (± 2.0) | −38 (± 34) | 0.873 | 0.838 |
| | top or second on the 4 closest-scored surfaces (16) | −21.0 (± 6.8) | −41.5 (± 2.0) | −61 (± 36) | 0.878 | 0.846 |
| | 9 with leave-out | −25.3 (± 7.5) | −41.1 (± 2.1) | −429 (± 48) | 0.867 | 0.815 |
| outward-aware 50 trees × depth 4 | top on every surface | — | — | — | 0.904 | 0.856 |
| | top or second on the 3 closest-scored surfaces (8) | −9.4 (± 2.8) | −14.3 (± 0.9) | −100 (± 27) | 0.929 | 0.897 |
| | top or second on the 4 closest-scored surfaces (16) | −9.5 (± 2.8) | −15.1 (± 0.9) | −105 (± 28) | 0.931 | 0.902 |
| | 9 with leave-out | −9.4 (± 2.8) | −13.4 (± 0.8) | −410 (± 47) | 0.924 | 0.877 |
| outward-aware 200 trees × depth 6 | top on every surface | — | — | — | 0.932 | 0.890 |
| | top or second on the 3 closest-scored surfaces (8) | −5.3 (± 1.8) | −8.7 (± 0.7) | −95 (± 24) | 0.947 | 0.920 |
| | 9 with leave-out | −4.9 (± 1.9) | −6.6 (± 0.7) | −360 (± 40) | 0.941 | 0.897 |
| TRUTH-ONLY ceiling | — | — | — | — | 0.982 | 0.974 |

- "Own cluster kept on IL1": of matched tracks with an own cluster on IL1. "On every surface": of matched tracks
  with an own cluster somewhere, the kept choice is the own cluster on every surface that has one.
- The χ² choice raises the share of fully correct choices by 3-6 points; the smaller the ranker, the more it gains.
- Top or second on the 4 closest-scored surfaces (16) over top or second on the 3 closest-scored surfaces (8): at most 2 µm. The fourth varied surface is rarely the wrong one.

### Per |η| benchmark [M]

Core width, µm.

| | \|η\| < 0.1 | 0.3-0.5 | 0.7-0.9 | 1.3-1.5 | 1.7-1.9 | 2.1-2.3 | \|η\| ≥ 2.3 |
|---|---|---|---|---|---|---|---|
| prompt z0, seedlessRefit | 46 ± 1 | 37 ± 1 | 45 ± 1 | 90 ± 2 | 159 ± 5 | 312 ± 8 | 379 ± 14 |
| prompt z0, TRUTH-ONLY ceiling | 48 ± 1 | 38 ± 1 | 47 ± 1 | 97 ± 3 | 175 ± 5 | 326 ± 10 | 395 ± 16 |
| prompt z0, outward-aware 50 trees × depth 4, top on every surface | 51 ± 1 | 41 ± 1 | 54 ± 1 | 114 ± 3 | 226 ± 8 | 430 ± 12 | 608 ± 39 |
| prompt z0, outward-aware 50 trees × depth 4, top or second on the 3 closest-scored surfaces (8) | 50 ± 1 | 40 ± 1 | 50 ± 1 | 103 ± 2 | 187 ± 5 | 386 ± 11 | 501 ± 21 |
| prompt z0, one-step form, 100 trees × depth 6 (Part A) | 147 ± 5 | 159 ± 4 | 239 ± 7 | 746 ± 35 | 1527 ± 75 | 2131 ± 69 | 2790 ± 131 |
| prompt d0, seedlessRefit | 24 ± 1 | 24 ± 1 | 27 ± 1 | 39 ± 1 | 49 ± 1 | 61 ± 2 | 67 ± 2 |
| prompt d0, TRUTH-ONLY ceiling | 25 ± 1 | 26 ± 1 | 29 ± 1 | 45 ± 1 | 53 ± 2 | 79 ± 2 | 82 ± 2 |
| prompt d0, outward-aware 50 trees × depth 4, top or second on the 3 closest-scored surfaces (8) | 26 ± 1 | 27 ± 1 | 30 ± 1 | 48 ± 1 | 58 ± 2 | 90 ± 2 | 98 ± 4 |
| b/c-daughter d0, seedlessRefit | 14 ± 2 | 15 ± 2 | 21 ± 3 | 28 ± 61 | 20 ± 3 | 27 ± 10 | – |
| b/c-daughter d0, TRUTH-ONLY ceiling | 17 ± 2 | 14 ± 2 | 24 ± 3 | 26 ± 11 | 31 ± 5 | 39 ± 10 | – |
| b/c-daughter d0, outward-aware 50 trees × depth 4, top or second on the 3 closest-scored surfaces (8) | 17 ± 2 | 17 ± 5 | 26 ± 4 | 46 ± 35 | 36 ± 10 | 123 ± 67 | – |
| b/c-daughter d0, tracks | 89 | 162 | 140 | 101 | 117 | 45 | 12 |

- Centrally (|η| < 0.9) the ranking form with top or second on the 3 closest-scored surfaces (8) is within 8-13 % of seedlessRefit in prompt z0 and prompt d0
  (b/c daughters: 17-26 µm against 14-21 µm, on 89-162 tracks per interval).
- Forward it is 15-30 % wider in prompt z0 and 20-50 % in prompt d0. Part of that is the fit itself: the ceiling is
  20-30 % wider than seedlessRefit in d0 at |η| ≥ 2.1, where the coefficient sets are per 0.1 of |η| and the disc
  lever arms vary inside a bin.

### The other three parameters, prompt tracks [M]

| estimator | 1/R [10⁻⁵ / cm] | φ0 [mrad] | tan λ [10⁻³] |
|---|---|---|---|
| OT track as it is | 8.23 ± 0.06 | 3.75 ± 0.03 | 8.13 ± 0.08 |
| seedlessRefit as stored | 7.97 ± 0.07 | 1.18 ± 0.01 | 2.57 ± 0.03 |
| TRUTH-ONLY ceiling | 6.51 ± 0.05 | 1.25 ± 0.01 | 2.71 ± 0.03 |
| outward-aware 50 trees × depth 4, top on every surface | 6.85 ± 0.06 | 1.41 ± 0.01 | 3.32 ± 0.05 |
| outward-aware 50 trees × depth 4, top or second on the 3 closest-scored surfaces (8) | 6.65 ± 0.06 | 1.31 ± 0.01 | 2.96 ± 0.04 |

tan λ, which the one-step trees left at 5.8-6.1, is at 3.0 with top or second on the 3 closest-scored surfaces (8).

### Cost [nodes M; LUTs, clocks and multiplications E]

**Scoring forests.** 236 forests per pipeline (one per slot; the forests of one surface are identical). LUTs = 12 per
trained split node.

| ranker | split nodes per forest | share of a full tree | LUTs per processor (2 pipelines) | share of a VU13P | clocks |
|---|---|---|---|---|---|
| 20 trees × depth 3 | 130-140 | 0.98 | 0.78M | 45 % | 10 |
| 50 trees × depth 4 | 530-690 | 0.83 | 3.7M | 212 % | 12 |
| 200 trees × depth 4 | 2,100-2,650 | 0.81 | 14M | 820 % | 14 |
| 200 trees × depth 6 | 4,000-7,300 | 0.48 | 37M | 2,170 % | 16 |

- In the low-cost case of the hardware document (1.5 LUTs per node plus 20 per tree), 50 trees × depth 4 is about
  2,000 LUTs per forest, 0.93M per processor, 54 % [E].
- IL1 and ID1 hold 128 of the 236 slots. Halving them halves the cost.

**Linear step.** k = surfaces with a cluster (measured mean 3.7, at most 8); n = 2k coordinates.

| | formula | at k = 3.7 | at k = 8 |
|---|---|---|---|
| one-pass fit | 5 n = 10 k | 37 | 80 |
| two-pass fit | 2 n + 2 k + 5 (n + 2 k) = 26 k | 97 | 208 |
| χ² | n² + n | 63 | 272 |
| top on every surface (no χ² needed) | | 97 | 208 |
| top or second on the 3 closest-scored surfaces (8) | 8 × (fit + χ²) | 1,280 | 3,840 |
| top or second on the 4 closest-scored surfaces (16) | 16 × (fit + χ²) | 2,560 | 7,680 |
| 9 with leave-out | 9 × (fit + χ²) | about 1,300 | 4,320 |

- At one track per clock every multiplication is a DSP slice: top or second on the 3 closest-scored surfaces (8) at the mean k is about 2,560 per processor
  (21 % of 12,288), top or second on the 4 closest-scored surfaces (16) about 5,120 (42 %). Hardware must provide for the largest k; a sharing of the terms
  common to all N combinations (only 3-4 surfaces change) would cut this several-fold and was not worked out.
- Coefficients: 312 sets were enough for these numbers.

## Part B: what was done

The two-step form in the coordinator's form (**a choice to show the physicist**: the task text asked for a tree
regression of five parameters as step 1; Part A measured that kind of regression as poor, so step 1 here is the
Part C ranker and fit). Full tables: `tables_part_b.md`, `tables_part_b_occupancy.md`.

- **Step 1.** The Part C outward-aware ranker (same forests, 20 trees × depth 3 or 50 trees × depth 4) on IL3, IL4, ID3, ID4 in the
  OT-only window; the top-ranked cluster per surface (score at least 0.1); a fixed-coefficient two-pass fit of all
  five parameters from those clusters only (206 coefficient sets, same bins and training tracks as Part C).
- **Step-1 class** = the number of outer surfaces whose cluster was used: 0 for 14.6 % of matched tracks, 1 for
  24.1 %, 2 for 61.3 % [M]. A track of class 0 keeps the OT track and the OT-only window. The class is known to the
  hardware; it comes from no cluster property.
- **Narrowed window.** The step-1 helix is projected to IL1, IL2, ID1, ID2 with the occupancy study's projection
  code. Own-cluster residuals (TRUTH label) on the training files TTbar 1, 2, 3, 5, 7 size a rectangle per surface,
  step-1 class (1, 2), |η| bin of 0.2 and pT class (below 3, 3-5, above 5 GeV): the smallest-area rectangle holding
  98.25 % of the own clusters, in units of the 68 % widths (cells with fewer than 300 pairs are pooled).
- **Occupancy** of that window: every cluster of the surface inside it, per crossing, on all eight TTbar files;
  containment on the files not used for sizing (TTbar 8, 9, 10).
- **Step 2.** A new scoring forest per inner surface (same size as step 1), trained on the clusters of the narrowed
  window. Inputs per slot: the four differences against the step-1 projection; the 22 OT inputs; the five step-1
  corrections, the step-1 class and the step-1 fit χ²; the number of clusters in the narrowed window; and, as in
  Part C, the nearest cluster of the next inner surface outward (IL2 for IL1, and so on).
  - The step-1 choice on IL3 / ID3 enters through the projection itself: the slot's differences are differences to
    a helix that already passes through the outer clusters.
  - Slots are filled nearest first; clusters beyond the slot count are dropped.
- **Final fit.** The Part C fit, unchanged (same 312 coefficient sets), over the step-1 clusters on the outer
  surfaces and the step-2 choices on the inner ones; top on every surface, top or second on the 3 closest-scored surfaces, and top, second or skip on the two least certain surfaces (9).
- **Fixed, not retuned:** score threshold 0.1 in both steps, leave-out price 100.
- **Process note.** The score threshold and the leave-out variant were introduced in Part C after test-file numbers
  had been seen (their values were then chosen on the validation file). Every number of Parts C and B with top on every surface, or with top or second on the 3 closest-scored surfaces (8),
  depends on the threshold, and every leave-out number on both; they are marked † in the summary. The truth-chosen
  ceiling and the "no score threshold" lines of Part C do not depend on them.

## Part B: results

### Step 1 [M]

Prompt tracks, core width:

| estimator | d0 [µm] | z0 [µm] | φ0 [mrad] | tan λ [10⁻³] |
|---|---|---|---|---|
| OT track as it is | 607 | 2302 | 3.75 | 8.13 |
| step 1, ranker 50 trees × depth 4 † | 184 | 554 | 2.34 | 5.39 |
| the same, tracks of class 1 or 2 only | 149 | 370 | 2.09 | 4.44 |
| step 1 with the true outer clusters (TRUTH-ONLY) | 181 | 533 | 2.30 | 5.19 |
| step 1, ranker 20 trees × depth 3 † | 189 | 576 | 2.37 | 5.53 |
| **as specified in the task: tree regression from the outer surfaces, 100 trees × depth 6 per output** | 33 | 869 | 1.19 | 6.47 |
| seedlessRefit as stored (all surfaces) | 36 | 89 | 1.18 | 2.57 |

- Step 1 is selection-limited almost nowhere: the ranker's result is within 2-4 % of the truth-chosen one. Two outer
  layers simply carry this much.
- **The one-line comparison with the as-specified step 1:** the tree regression is 1.6 times wider in z0 and 1.2
  times in tan λ, which are what the z side of the narrowed window needs. Its d0 and φ0 look better for prompt tracks
  because, as in Part A, it has the OT d0 as an input and learns "d0 = 0".

### The narrowed window [M]

Own-cluster residuals against the projection (training files), ranker 50 trees × depth 4:

| surface | step-1 class | r-φ core [µm] | z or r core [µm] | r-φ 98 % point [µm] | z or r 98 % point [µm] |
|---|---|---|---|---|---|
| IL1 | 0 (OT track) | 627 | 2647 | 3621 | 45254 |
| IL1 | 1 | 162 | 484 | 1315 | 9245 |
| IL1 | 2 | 71 | 155 | 490 | 2180 |
| IL2 | 0 (OT track) | 505 | 2320 | 2786 | 29631 |
| IL2 | 1 | 91 | 277 | 827 | 5132 |
| IL2 | 2 | 31 | 57 | 175 | 524 |
| ID1 | 0 (OT track) | 331 | 916 | 2341 | 9820 |
| ID1 | 1 | 80 | 118 | 877 | 2633 |
| ID1 | 2 | 49 | 78 | 761 | 1714 |
| ID2 | 0 (OT track) | 282 | 818 | 2437 | 8474 |
| ID2 | 1 | 58 | 80 | 1089 | 3101 |
| ID2 | 2 | 28 | 55 | 541 | 1068 |

- With two outer clusters the core shrinks 9-17 times on IL1 and 16-40 times on IL2. **The 98 % points shrink much
  less** (7-20 times on IL1, 16-57 on IL2, 3-8 on the discs): the 98 % points are 6-22 core widths out, so a 98 % window
  is mostly tail.

**Occupancy** (clusters per crossing, own cluster included; all eight files; 50 trees × depth 4 ranker):

| surface | \|η\| | crossings | narrowed: mean | 90 % | 99 % | fit in 2 / 4 / 8 / 16 slots | OT-only: mean | 90 % | 99 % | fit in 2 / 4 / 8 / 16 slots |
|---|---|---|---|---|---|---|---|---|---|---|
| IL1 | all | 148,603 | 18.8 | 56 | 151 | 0.41 / 0.47 / 0.56 / 0.70 | 38.0 | 88 | 191 | 0.02 / 0.07 / 0.24 / 0.44 |
| IL1 | < 0.1 | 6,345 | 5.7 | 2 | 106 | 0.92 / 0.94 / 0.95 / 0.95 | 5.9 | 10 | 14 | 0.09 / 0.35 / 0.83 / 1.00 |
| IL1 | 0.3-0.5 | 12,124 | 6.4 | 3 | 136 | 0.90 / 0.92 / 0.93 / 0.93 | 9.6 | 16 | 27 | 0.03 / 0.12 / 0.48 / 0.91 |
| IL1 | 0.7-0.9 | 12,267 | 5.1 | 12 | 68 | 0.80 / 0.87 / 0.89 / 0.92 | 10.2 | 16 | 36 | 0.01 / 0.08 / 0.42 / 0.92 |
| IL1 | 1.3-1.5 | 12,630 | 38.4 | 86 | 220 | 0.03 / 0.10 / 0.30 / 0.49 | 72.6 | 113 | 257 | 0.00 / 0.00 / 0.00 / 0.02 |
| IL1 | 1.7-1.9 | 12,953 | 23.4 | 58 | 103 | 0.03 / 0.07 / 0.19 / 0.51 | 54.5 | 82 | 195 | 0.00 / 0.00 / 0.00 / 0.02 |
| IL1 | 2.1-2.3 | 12,506 | 20.9 | 36 | 92 | 0.05 / 0.11 / 0.19 / 0.43 | 65.4 | 114 | 177 | 0.00 / 0.01 / 0.01 / 0.05 |
| IL1 | ≥ 2.3 | 6,828 | 26.4 | 51 | 95 | 0.03 / 0.05 / 0.10 / 0.32 | 52.2 | 83 | 119 | 0.00 / 0.01 / 0.02 / 0.05 |
| IL2 | all | 118,695 | 4.3 | 12 | 38 | 0.70 / 0.79 / 0.86 / 0.93 | 7.3 | 16 | 45 | 0.29 / 0.53 / 0.74 / 0.91 |
| IL2 | < 0.1 | 6,346 | 2.2 | 1 | 30 | 0.94 / 0.95 / 0.95 / 0.95 | 2.3 | 4 | 6 | 0.63 / 0.93 / 1.00 / 1.00 |
| IL2 | 0.7-0.9 | 12,269 | 2.0 | 3 | 19 | 0.89 / 0.91 / 0.95 / 0.98 | 3.3 | 6 | 9 | 0.37 / 0.78 / 0.99 / 1.00 |
| IL2 | 1.3-1.5 | 12,335 | 7.9 | 15 | 62 | 0.38 / 0.51 / 0.67 / 0.92 | 14.6 | 21 | 92 | 0.03 / 0.08 / 0.30 / 0.80 |
| IL2 | 1.7-1.9 | 9,516 | 5.0 | 12 | 26 | 0.41 / 0.68 / 0.84 / 0.95 | 10.7 | 18 | 47 | 0.08 / 0.16 / 0.42 / 0.87 |
| ID1 | all | 74,050 | 5.5 | 10 | 34 | 0.37 / 0.62 / 0.85 / 0.96 | 12.8 | 29 | 47 | 0.14 / 0.28 / 0.47 / 0.70 |
| ID1 | 1.7-1.9 | 13,000 | 3.7 | 7 | 14 | 0.40 / 0.74 / 0.95 / 0.99 | 10.0 | 19 | 34 | 0.07 / 0.21 / 0.51 / 0.86 |
| ID1 | 2.1-2.3 | 12,999 | 8.2 | 14 | 83 | 0.19 / 0.44 / 0.76 / 0.93 | 24.9 | 41 | 58 | 0.01 / 0.02 / 0.06 / 0.26 |
| ID1 | ≥ 2.3 | 7,240 | 10.7 | 18 | 100 | 0.09 / 0.28 / 0.63 / 0.89 | 22.0 | 33 | 44 | 0.00 / 0.01 / 0.04 / 0.27 |
| ID2 | all | 60,826 | 4.1 | 7 | 30 | 0.51 / 0.78 / 0.93 / 0.98 | 9.1 | 21 | 37 | 0.20 / 0.39 / 0.61 / 0.83 |
| ID2 | 1.7-1.9 | 12,977 | 2.3 | 4 | 8 | 0.68 / 0.92 / 0.99 / 1.00 | 4.8 | 9 | 17 | 0.27 / 0.59 / 0.88 / 0.99 |
| ID2 | 2.1-2.3 | 13,072 | 5.6 | 9 | 67 | 0.39 / 0.69 / 0.89 / 0.96 | 16.1 | 29 | 45 | 0.02 / 0.06 / 0.21 / 0.59 |

Every |η| line: `tables_part_b_occupancy.md`. By step-1 class, all |η|:

| surface | step-1 class | share of crossings | mean | 90 % | 99 % | fit in 2 / 4 / 8 / 16 slots | containment, held out |
|---|---|---|---|---|---|---|---|
| IL1 | 0 | 0.152 | 68.0 | 132 | 251 | 0.01 / 0.03 / 0.07 / 0.13 | 0.928 |
| IL1 | 1 | 0.239 | 19.2 | 39 | 129 | 0.04 / 0.14 / 0.37 / 0.66 | 0.974 |
| IL1 | 2 | 0.609 | 6.3 | 20 | 42 | 0.65 / 0.71 / 0.76 / 0.86 | 0.980 |
| IL2 | 0 | 0.178 | 14.6 | 30 | 68 | 0.09 / 0.18 / 0.38 / 0.70 | 0.933 |
| IL2 | 1 | 0.270 | 4.3 | 8 | 35 | 0.54 / 0.78 / 0.90 / 0.94 | 0.973 |
| IL2 | 2 | 0.552 | 1.1 | 1 | 4 | 0.98 / 1.00 / 1.00 / 1.00 | 0.979 |
| ID1 | 0 | 0.277 | 6.7 | 14 | 35 | 0.24 / 0.50 / 0.77 / 0.92 | 0.962 |
| ID1 | 1 | 0.325 | 4.8 | 7 | 87 | 0.58 / 0.81 / 0.94 / 0.97 | 0.975 |
| ID1 | 2 | 0.399 | 5.2 | 10 | 19 | 0.28 / 0.54 / 0.84 / 0.98 | 0.981 |
| ID2 | 0 | 0.257 | 4.5 | 9 | 27 | 0.43 / 0.71 / 0.89 / 0.96 | 0.961 |
| ID2 | 1 | 0.256 | 4.7 | 5 | 86 | 0.70 / 0.88 / 0.94 / 0.96 | 0.977 |
| ID2 | 2 | 0.487 | 3.5 | 7 | 14 | 0.45 / 0.76 / 0.95 / 1.00 | 0.980 |

- **The mean occupancy halves** (IL1 38 → 19, IL2 7.3 → 4.3, ID1 12.8 → 5.5, ID2 9.1 → 4.1), and centrally (|η| < 0.9)
  80-92 % of IL1 crossings now hold at most 2 clusters (OT-only window: 1-9 %).
- **The tail does not go away.** 15-28 % of crossings are class 0 and keep the OT-only window; where the IL1
  occupancy is worst (|η| 1.3-1.9) few tracks have two outer surfaces at all (IL3 ends near |η| 1.4, ID3 starts
  near 1.7).
- **Containment on the held-out files is 97.0-97.5 %, not 98 %** (97.2 % on IL1): 97.9-98.1 % for class 2, 97.3-97.7 %
  for class 1, and 92.8-96.2 % for class 0, whose tracks are a harder sub-sample for the OT-only window than the average
  it was sized on.
- **Slot counts.**
  - By the rule I declared (every cluster of the window in at least 98 % of crossings): **IL1 128, IL2 32, ID1 32,
    ID2 32.** The 98 % points are 127, 31, 23 and 18 clusters. This is no reduction: the same rule applied to the
    OT-only window gives 256, 64, 64, 32.
  - "IL1 needs at most 8 slots to hold every cluster in 98 % of crossings" (declared with the first form of Part B):
    **not met**; 8 slots hold everything in 56 % of crossings.
  - **What I would choose: IL1 8, IL2 4, ID1 8, ID2 4, filled nearest first.** The declared rule asks for more than
    the ranking needs: what matters is whether the own cluster is among the nearest few, and it is (next table), and
    the resolution with 8 / 4 / 8 / 4 is the same as with 128 / 32 / 32 / 32 (below).
  - Outer surfaces: IL3 8, IL4 4, ID3 8, ID4 4 instead of 16, 4, 16, 8 costs 0.0-0.4 points of own clusters in the
    slots (IL3 98.35 → 98.35 %, ID3 98.31 → 98.15 %, ID4 98.31 → 97.89 %) [M].

### Step 2: own-cluster rates [M]

Same denominator as Part C. Both steps' rankers of the same size; outer slots 8 / 4 / 8 / 4, inner slots
8 / 4 / 8 / 4. †

| IL1 | all | \|η\| < 0.1 | 0.3-0.5 | 0.7-0.9 | 1.3-1.5 | 1.7-1.9 | 2.1-2.3 | ≥ 2.3 |
|---|---|---|---|---|---|---|---|---|
| nearest in the OT-only window (Part C) | 0.530 | 0.743 | 0.694 | 0.627 | 0.475 | 0.376 | 0.342 | 0.321 |
| seedlessRefit's attached is own | 0.924 | 0.961 | 0.956 | 0.949 | 0.900 | 0.910 | 0.886 | 0.887 |
| one-stage ranker 50 trees × depth 4, top-1 (Part C) | 0.918 | 0.955 | 0.938 | 0.930 | 0.912 | 0.888 | 0.885 | 0.879 |
| own cluster in the 8 step-2 slots (ceiling) | 0.959 | 0.975 | 0.973 | 0.969 | 0.948 | 0.948 | 0.950 | 0.957 |
| **two-step, 50 trees × depth 4: top-1** | 0.947 | 0.972 | 0.971 | 0.962 | 0.924 | 0.926 | 0.940 | 0.944 |
| two-step, 50 trees × depth 4: top-2 | 0.956 | 0.974 | 0.973 | 0.967 | 0.942 | 0.944 | 0.947 | 0.954 |
| **two-step, 20 trees × depth 3: top-1** | 0.934 | 0.967 | 0.966 | 0.954 | 0.896 | 0.904 | 0.924 | 0.925 |

| IL2 | all | \|η\| < 0.1 | 0.3-0.5 | 0.7-0.9 | 1.3-1.5 | 1.7-1.9 |
|---|---|---|---|---|---|---|
| seedlessRefit's attached is own | 0.937 | 0.962 | 0.964 | 0.952 | 0.906 | 0.914 |
| own cluster in the 4 step-2 slots (ceiling) | 0.965 | 0.969 | 0.973 | 0.970 | 0.958 | 0.964 |
| two-step, 50 trees × depth 4: top-1 | 0.958 | 0.967 | 0.971 | 0.965 | 0.943 | 0.952 |
| two-step, 20 trees × depth 3: top-1 | 0.950 | 0.966 | 0.969 | 0.964 | 0.923 | 0.941 |

- **The two-step 50 trees × depth 4 ranker is above seedlessRefit on IL1 at every |η|**, by 1-6 points; the 20 trees × depth 3 one is within
  0.6 points below to 4 points above. Discs: ID1 0.957 and ID2 0.954 against 0.920 and 0.922.
- The price is the ceiling: the own cluster is in the 8 IL1 slots for 95.9 % of crossings, against 98.2 % in the 64
  one-stage slots. The ranker then takes 98.7 % of what is there.

### Step 2: resolution [M]

Core width ± error (95 % width), µm; test files; the last two columns are the change against the one-stage Part C
result with the same ranker and the same variant, with the paired error. All lines †.

| ranker, outer slots | inner slots | variant | b/c-daughter d0 | displaced d0 | prompt z0 | prompt d0 | against Part C: b/c d0 | prompt z0 |
|---|---|---|---|---|---|---|---|---|
| — | — | seedlessRefit as stored | 20 ± 1 (673) | 365 ± 49 | 89 ± 1 (1502) | 36 ± 0 | | |
| — | — | TRUTH-ONLY ceiling of the fit (Part C) | 24 ± 1 | 462 ± 34 | 96 ± 1 | 40 ± 0 | | |
| 50 trees × depth 4, 16 / 4 / 16 / 8 | 128 / 32 / 32 / 32 (declared rule) | top on every surface | 26 ± 1 (513) | 698 ± 57 | 103 ± 1 (2088) | 42 ± 0 | −11.3 (± 3.1) | −17.8 (± 1.0) |
| | | top or second on the 3 closest-scored surfaces (8) | 25 ± 1 (461) | 677 ± 51 | 99 ± 1 (1660) | 41 ± 0 | −3.2 (± 1.1) | −6.6 (± 0.6) |
| 50 trees × depth 4, 16 / 4 / 16 / 8 | 8 / 4 / 8 / 4 | top on every surface | 26 ± 1 (537) | 668 ± 47 | 102 ± 1 (2064) | 42 ± 0 | −11.4 (± 3.1) | −18.1 (± 1.0) |
| | | top or second on the 3 closest-scored surfaces (8) | 25 ± 1 (471) | 645 ± 48 | 100 ± 1 (1650) | 41 ± 0 | −3.3 (± 1.1) | −6.4 (± 0.6) |
| **50 trees × depth 4, 8 / 4 / 8 / 4** | **8 / 4 / 8 / 4** | **top on every surface** | **26 ± 2 (513)** | **670 ± 50** | **103 ± 2 (2111)** | 42 ± 0 | −11.2 (± 3.1) | −17.7 (± 1.0) |
| | | top or second on the 3 closest-scored surfaces (8) | 25 ± 1 (480) | 635 ± 46 | 100 ± 1 (1680) | 41 ± 0 | −3.4 (± 1.1) | −6.2 (± 0.6) |
| | | 9 with leave-out | 25 ± 1 (519) | 596 ± 44 | 101 ± 1 (2016) | 41 ± 0 | −3.2 (± 1.1) | −6.3 (± 0.7) |
| 20 trees × depth 3, 16 / 4 / 16 / 8 | 128 / 32 / 32 / 32 (declared rule) | top or second on the 3 closest-scored surfaces (8) | 27 ± 2 (780) | 799 ± 62 | 106 ± 2 (3060) | 43 ± 0 | −10.7 (± 3.1) | −19.2 (± 1.1) |
| **20 trees × depth 3, 8 / 4 / 8 / 4** | **8 / 4 / 8 / 4** | **top on every surface** | **28 ± 2 (890)** | **800 ± 63** | **110 ± 2 (3374)** | 44 ± 0 | −29.5 (± 8.4) | −55.4 (± 2.6) |
| | | top or second on the 3 closest-scored surfaces (8) | 26 ± 1 (694) | 757 ± 53 | 104 ± 2 (2602) | 42 ± 0 | −11.1 (± 3.1) | −21.5 (± 1.1) |
| | | 9 with leave-out | 26 ± 2 (545) | 613 ± 39 | 105 ± 2 (2834) | 43 ± 0 | −5.6 (± 1.9) | −18.6 (± 1.1) |

- **With two steps, top on every surface is enough**: 26-28 µm and 103-110 µm, inside the 1.5 × seedlessRefit targets (30 and
  134 µm) for both ranker sizes, and at or below the one-stage top or second on the 3 closest-scored surfaces (8) result of the 50 trees × depth 4 ranker (28 and 106 µm).
- **The slot count hardly matters**: 128 / 32 / 32 / 32 and 8 / 4 / 8 / 4 agree within 1 µm; halving the outer slots
  changes nothing for the 50 trees × depth 4 ranker and 0-1 µm for the 20 trees × depth 3 one (displaced d0 743 → 800 µm at top on every surface).
- **The small ranker gains most**: 20 trees × depth 3 with top on every surface goes from 57 and 165 µm (one stage) to 28 and 110 µm.
- **Displaced tracks**: 635-800 µm without leave-out (one stage: 990-1130), 596-627 µm with it; seedlessRefit 365,
  ceiling 462.
- **Tails**: the 95 % width of prompt z0 is 2,100 µm at top on every surface and 1,650-1,680 µm at top or second on the 3 closest-scored surfaces (8) for the 50 trees × depth 4 ranker
  (one stage: 5,260 and 3,060; seedlessRefit 1,502).
- Against the ceiling of the fit (24 and 96 µm) the two-step 50 trees × depth 4 result is within 1-3 µm in d0 and 4-7 µm in z0.
  What remains to seedlessRefit is then mostly the fixed-coefficient fit itself.

### Cost, next to the one-stage Part C numbers [nodes M; the rest E]

Scoring forests, both pipelines of a processor. High-cost: 12 LUTs per trained split node. Low-cost: 1.5 LUTs per
node plus 20 per tree. Budget for trees in the hardware document: 864k LUTs (half a VU13P).

| ranker | configuration | forests per pipeline | high-cost LUTs | share of a VU13P | low-cost LUTs | share |
|---|---|---|---|---|---|---|
| 20 trees × depth 3 | one stage (Part C), 236 slots | 236 | 779k | 45 % | 286k | 17 % |
| 20 trees × depth 3 | two-step, outer 16 / 4 / 16 / 8, inner 128 / 32 / 32 / 32 (declared rule) | 268 | 888k | 51 % | 325k | 19 % |
| 20 trees × depth 3 | two-step, outer 16 / 4 / 16 / 8, inner 8 / 4 / 8 / 4 | 68 | 225k | 13 % | 82k | 5 % |
| 20 trees × depth 3 | **two-step, outer 8 / 4 / 8 / 4, inner 8 / 4 / 8 / 4** | 48 | **159k** | **9 %** | 58k | 3 % |
| 50 trees × depth 4 | one stage (Part C), 236 slots | 236 | 3,658k | 212 % | 929k | 54 % |
| 50 trees × depth 4 | two-step, outer 16 / 4 / 16 / 8, inner 128 / 32 / 32 / 32 (declared rule) | 268 | 4,134k | 239 % | 1,053k | 61 % |
| 50 trees × depth 4 | two-step, outer 16 / 4 / 16 / 8, inner 16 / 8 / 16 / 8 | 92 | 1,383k | 80 % | 357k | 21 % |
| 50 trees × depth 4 | two-step, outer 16 / 4 / 16 / 8, inner 8 / 4 / 8 / 4 | 68 | 998k | 58 % | 261k | 15 % |
| 50 trees × depth 4 | **two-step, outer 8 / 4 / 8 / 4, inner 8 / 4 / 8 / 4** | 48 | **710k** | **41 %** | 185k | 11 % |

Multiplications per pipeline (k = surfaces with a cluster; step-1 fit 26 k₁ with k₁ at most 2, mean 1.5; final fit
26 k and χ² 4 k² + 2 k as in Part C; the step-2 projection update about 40, from the hardware document):

| | one stage, top on every surface | one stage, top or second on the 3 closest-scored surfaces (8) | two-step, top on every surface | two-step, top or second on the 3 closest-scored surfaces (8) |
|---|---|---|---|---|
| at the mean k | 97 | about 1,280 | 38 + 40 + 97 = about 175 | 38 + 40 + 1,280 = about 1,360 |
| at the largest k (8; 2 in step 1) | 208 | 3,840 | 52 + 40 + 208 = 300 | 52 + 40 + 3,840 = about 3,930 |
| resolution reached, 50 trees × depth 4 ranker [µm] | 37 / 120 | 28 / 106 | 26 / 103 | 25 / 100 |

Latency, by the hardware document's stage numbers (rough; not a firmware estimate):

| stage | one stage, top or second on the 3 closest-scored surfaces (8) | two-step, top on every surface | two-step, top or second on the 3 closest-scored surfaces (8) |
|---|---|---|---|
| receive, project, fetch, differences | 18-27 | 18-27 | 18-27 |
| slot filling (no sort needed), outer nearest | 11-13 (up to 64 slots) | 7-9 (up to 8 slots) | 7-9 |
| scoring forest, top-ranked per surface | 16-18 | 14-16 | 14-16 |
| step-1 fit (two passes, no χ²) | — | about 20 | about 20 |
| step 2: projection update, fetch, differences, slots, nearest | — | 16-19 | 16-19 |
| step 2: scoring forest, top-2 | — | 13-16 | 13-16 |
| choice of the surfaces to vary | 6 | — | 6 |
| final fit (two passes), χ², final choice | about 34 | about 20 | about 34 |
| output | 2-4 | 2-4 | 2-4 |
| **total** | **87-102 clocks, 0.36-0.43 µs** | **110-131 clocks, 0.46-0.55 µs** | **130-151 clocks, 0.54-0.63 µs** |

- The extra sequential stage costs about 25-30 clocks (0.10-0.13 µs) at equal N. Two steps with top on every surface are about 25
  clocks slower than one stage with top or second on the 3 closest-scored surfaces (8), for a better resolution, 7 times fewer multiplications and 5 times fewer
  forests.
- Decision steps added by the second stage: the step-1 top-ranked cluster per outer surface (a comparator tree over
  at most 8 scores), and the step-1 class (a count of at most 4 flags) that selects the window table.

## Follow-up 1: a second-best option on the two innermost layers

Two-step form, slots 8 / 4 / 8 / 4 on outer and inner surfaces, both ranker sizes. Score threshold 0.1 and leave-out
price 100 frozen; every line below is †. Code: `fu1.py`; numbers: `eval/fu1_results.json` on WDMac.

**What was measured.**
- **Inner top or second:** the top-ranked cluster on the outer surfaces; top-ranked or second-ranked on each of the track's
  two innermost surfaces; 4 fits; the lowest χ² is kept.
- **Inner top, second or skip:** the same with "no cluster on this surface" as a third option; 9 fits; the lowest
  χ² + 100 × (surfaces left empty) is kept.
- **"Two innermost surfaces" of a track** = the first two of IL1, IL2, ID1, ID2, in that order along the track, on
  which step 2 has a cluster above the threshold. That is IL1 + IL2 for barrel tracks, ID1 + ID2 for disc tracks,
  and for a mixed track the first two it meets (for example IL1 + ID1). A third or fourth inner surface keeps its
  top-ranked cluster. This treatment of mixed tracks is my choice.
- Compared on the same test tracks with the top choice only (top on every surface) and with my top or second on the 3 closest-scored surfaces (8) (top-2 varied on the 3
  surfaces, outer or inner, with the closest scores).

### Resolution [M]

Core width ± error (95 % width), µm:

| ranker | variant | b/c-daughter d0 | prompt z0 | displaced d0 |
|---|---|---|---|---|
| — | seedlessRefit as stored | 20 ± 1 (673) | 89 ± 1 (1502) | 365 ± 49 |
| 20 trees × depth 3 | top choice only (top on every surface) | 27.9 ± 1.6 (890) | 109.6 ± 1.6 (3374) | 800 ± 63 |
| 20 trees × depth 3 | **inner top or second (4 fits)** | 26.5 ± 1.5 (734) | 106.6 ± 1.5 (2758) | 773 ± 54 |
| 20 trees × depth 3 | **inner top, second or skip (9 fits)** | 26.7 ± 1.6 (629) | 106.4 ± 1.6 (2882) | 625 ± 44 |
| 20 trees × depth 3 | top or second on the 3 closest-scored surfaces (8) | 26.4 ± 1.4 (694) | 104.2 ± 1.6 (2602) | 757 ± 53 |
| 20 trees × depth 3 | 9 with leave-out, Part C rule (any 2 surfaces) | 26.5 ± 1.6 (545) | 105.4 ± 1.6 (2834) | 613 ± 39 |
| 50 trees × depth 4 | top choice only (top on every surface) | 26.2 ± 1.5 (513) | 102.7 ± 1.5 (2111) | 670 ± 50 |
| 50 trees × depth 4 | **inner top or second (4 fits)** | 25.0 ± 1.4 (477) | 101.3 ± 1.5 (1785) | 654 ± 48 |
| 50 trees × depth 4 | **inner top, second or skip (9 fits)** | 25.0 ± 1.5 (589) | 101.8 ± 1.5 (2091) | 620 ± 46 |
| 50 trees × depth 4 | top or second on the 3 closest-scored surfaces (8) | 24.6 ± 1.3 (480) | 99.8 ± 1.4 (1680) | 635 ± 46 |
| 50 trees × depth 4 | 9 with leave-out, Part C rule (any 2 surfaces) | 24.7 ± 1.4 (519) | 100.7 ± 1.5 (2016) | 596 ± 44 |

Change of the core width with its paired error, µm:

| ranker | variant | against top choice only: b/c d0 | prompt z0 | displaced d0 | against top or second on the 3 closest-scored surfaces (8): b/c d0 | prompt z0 | displaced d0 |
|---|---|---|---|---|---|---|---|
| 20 trees × depth 3 | inner top or second | −1.4 (± 0.7) | −3.0 (± 0.5) | −27 (± 19) | +0.1 (± 0.4) | +2.4 (± 0.5) | +16 (± 8) |
| 20 trees × depth 3 | inner top, second or skip | −1.1 (± 0.7) | −3.2 (± 0.5) | −175 (± 37) | +0.4 (± 0.6) | +2.2 (± 0.5) | −132 (± 29) |
| 50 trees × depth 4 | inner top or second | −1.1 (± 0.7) | −1.4 (± 0.4) | −17 (± 11) | +0.5 (± 0.5) | +1.5 (± 0.4) | +18 (± 10) |
| 50 trees × depth 4 | inner top, second or skip | −1.1 (± 0.6) | −1.0 (± 0.4) | −50 (± 18) | +0.5 (± 0.6) | +1.9 (± 0.4) | −15 (± 15) |

- **The inner top or second buys little in the core:** 1.1-1.4 µm in b/c-daughter d0 (1.5-2 paired errors) and 1.4-3.0 µm
  in prompt z0 (3-6 paired errors). It buys more in the tail: the 95 % width of prompt z0 goes from 3,374 to
  2,758 µm (20 trees × depth 3) and from 2,111 to 1,785 µm (50 trees × depth 4).
- **It gets most of what top or second on the 3 closest-scored surfaces (8) gets** in d0 (equal within errors) and is 1.5-2.4 µm behind it in z0: top or second on the 3 closest-scored surfaces (8) can also
  vary an outer surface.
- **The empty option is what moves displaced tracks:** 800 → 625 µm (20 trees × depth 3) and 670 → 620 µm (50 trees × depth 4), at no cost
  for the other two numbers. It is as good as the Part C leave-out rule within errors.

### How often the kept combination is right [M]

Matched test tracks.

| ranker | variant | own cluster kept on IL1 | on IL2 | on every surface that has one |
|---|---|---|---|---|
| 20 trees × depth 3 | top choice only | 0.924 | 0.948 | 0.898 |
| 20 trees × depth 3 | inner top or second | 0.930 | 0.954 | 0.907 |
| 20 trees × depth 3 | inner top, second or skip | 0.927 | 0.942 | 0.900 |
| 20 trees × depth 3 | top or second on the 3 closest-scored surfaces (8) | 0.930 | 0.954 | 0.915 |
| 50 trees × depth 4 | top choice only | 0.941 | 0.956 | 0.918 |
| 50 trees × depth 4 | inner top or second | 0.943 | 0.957 | 0.922 |
| 50 trees × depth 4 | inner top, second or skip | 0.942 | 0.950 | 0.918 |
| 50 trees × depth 4 | top or second on the 3 closest-scored surfaces (8) | 0.944 | 0.958 | 0.929 |
| — | seedlessRefit's attached cluster | 0.924 | 0.937 | — |

Leaving a surface empty, against seedlessRefit on the same tracks (3,330 crossings of IL1 and 2,529 of IL2 by
matched tracks that have no own cluster there):

| | no own cluster on IL1: surface left empty | no own cluster on IL2: left empty | own cluster on IL1 exists but is not used |
|---|---|---|---|
| seedlessRefit | 73.4 % | 91.7 % | 5.0 % attached nothing, 2.6 % attached another |
| two-step 50 trees × depth 4, top choice only | 75.0 % (threshold or empty window) | 84.6 % | 0.6 % below the threshold; 5.3 % another or none offered |
| two-step 50 trees × depth 4, inner top, second or skip | 76.7 % | 87.4 % | 0.8 % left out; 5.0 % another or none offered |
| two-step 20 trees × depth 3, top choice only | 59.4 % | 72.1 % | 1.0 %; 6.6 % |
| two-step 20 trees × depth 3, inner top, second or skip | 64.9 % | 81.0 % | 1.3 %; 6.0 % |

- The second-best option raises the share of tracks with every surface right by 0.4-0.9 points; top or second on the 3 closest-scored surfaces (8) by 1.1-1.7.
- **Most of the "leave empty" work is done by the score threshold and the narrow window, not by the leave-out
  option.** Of the cases where a cluster is offered on IL1 although none is the track's own, inner top, second or skip with
  the price of 100 empties only 6.6 % (50 trees × depth 4) and 13.6 % (20 trees × depth 3). A choice rule on a statistical footing
  (follow-up 2) has room to work here.
- The 50 trees × depth 4 two-step form leaves IL1 empty about as often as seedlessRefit when there is nothing to attach, and
  loses fewer existing own clusters.

### Cost with sharing [E]

**The ranker cost does not change at all.** The forests already score every slot; only the selection after them
changes.

**Multiplications.** k = surfaces with a cluster (mean 3.7, at most 8); the two inner surfaces carry 2 candidates.
- The fit is a sum of per-surface contributions, so each candidate's contribution is formed once and the 4 (or 9)
  fits differ only in which terms are added.
- Per surface candidate, formed once: 10 (its two differences into five parameters), 4 (into the first-pass φ0 and
  tan λ corrections), and 10 (its radius offset into the two five-component radius terms): **24**.
- **The two-pass radius correction is the only part that cannot be shared:** each combination multiplies its own
  first-pass φ0 and tan λ corrections with its summed radius terms, **10 per combination**. Without the radius
  correction the 4 fits would need no multiplication beyond the shared terms.
- χ² as a quadratic form, split into outer-outer (once), outer-inner (once per inner surface, then 2 per
  candidate), inner self terms (5 per candidate) and inner-inner (16): n_o² + 5 n_o + 44 for the four values, with
  n_o = 2 (k − 2) outer coordinates.
- With the empty option the surface pattern changes, and with it the coefficient set: sharing works inside each of
  the four patterns (both present, one empty, the other empty, both empty) but not across them.

| per pipeline | at the mean k = 3.7 | at k = 8 | without sharing, mean k |
|---|---|---|---|
| top choice only: fit, 24 k + 10 | 99 | 202 | 97 |
| inner top or second: 4 fits, 24 (k + 2) + 40 | 177 | 280 | 388 |
| inner top or second: 4 χ² values | 73 | 248 | 252 |
| **inner top or second, total** | **250** | **528** | 640 |
| inner top, second or skip: 9 fits, 96 k + 90 | 445 | 858 | 873 |
| inner top, second or skip: 9 χ² values, 4 n_o² + 12 n_o + 72 | 159 | 792 | 567 |
| **inner top, second or skip, total** | **about 600** | **1,650** | 1,440 |
| for comparison, top or second on the 3 closest-scored surfaces (8), unshared | 1,280 | 3,840 | |

Add 38-52 for the step-1 fit and about 40 for the step-2 projection update in every case. So the second-best
option costs about 150 multiplications more than the top choice at the mean (250 against 99), and about 330 at the
largest pattern: 2.4 % and 5.4 % of the device's DSP slices for two pipelines if every multiplication is one slice.

**Comparators and clocks.**
- Top-2 instead of top-1 per inner surface: IL1 or ID1 (8 slots) about 12 comparators instead of 7, IL2 or ID2
  (4 slots) 5 instead of 3; one more level.
- The final choice among 4: 3 comparators, 2 levels; among 9: 8 comparators, 4 levels, plus the price added to the
  χ² (one small adder per combination).
- No choice of "which surfaces to vary" is needed (top or second on the 3 closest-scored surfaces (8) needs a sort of the score margins, 6 levels).
- Added clocks against the top choice only: the χ² (multiplication 3, adder tree 4-5), the final choice 2-4, one
  level for the top-2: **about 10-13 clocks.** Two-step chain: 110-131 clocks with the top choice, about 121-144
  (0.50-0.60 µs) with the inner top or second, 130-151 with top or second on the 3 closest-scored surfaces (8).

### Two options on all four layers: cost only, not measured [E]

- Each of the outer top-or-second combinations is its own step-1 track, so each needs its own projection update, window
  fetch, slot filling and **its own instance of the step-2 forests**: 4 × 24 inner forests + 24 outer = 120 forests
  per pipeline instead of 48.
  - Depth 20 trees × depth 3: about 400k LUTs per processor (23 % of a VU13P) instead of 159k.
  - Depth 50 trees × depth 4: about 1.81M (105 %) instead of 710k. It no longer fits the high-cost case.
- Fits: 4 step-1 fits (shared: about 136 multiplications), 4 projection updates (about 160), and 16 final fits and
  χ² values (shared: about 640 and several hundred).
- What it could buy is bounded by how often the outer top choice is wrong where the second is right: IL3 0.4
  points, IL4 0.5, ID3 1.7, ID4 3.4 (one-stage 50 trees × depth 4 ranker, top-1 against top-2), and step 1 with the ranker's
  choice is already within 2-4 % of step 1 with the true outer clusters. I did not measure it: it needs the whole
  chain (step-1 estimates, windows, candidates, rankers) four times over with new bookkeeping, and the bound says
  the gain is small against a 2.5-fold forest cost.

## Follow-up 2: broken-line fit coefficients from first principles

Code: `fu2.py` (model, ceiling), `fu2b.py` (fixed tables, ranker choices, leave-out), `fu2c.py` (tables with ladder
groups). Numbers: `eval/fu2_ceiling.json`, `eval/fu2b_results.json`, `eval/fu2c_results.json` on WDMac.

### What was built

**Literature check** [looked up earlier in this project's context, not re-fetched now]: General Broken Lines
(Kleinwort, NIM A 673 (2012) 107, arXiv:1201.4320) is a global least-squares refit with the scattering kinks as
explicit parameters, equivalent to the Kalman filter and smoother for the same linear model. When this section was written I had not
opened the paper (it is quoted in the next section); the statement was taken from the coordinator's summary and from the general result that, for a
linear Gaussian model, the least-squares solution is the conditional mean, a linear map from the measurements.

**The model** (linear, Gaussian), with e = (OT parameters − true parameters) at the point of closest approach:
- difference of a cluster on surface s against the OT-only projection:
  x_s = D_s e − D_s Σ (kinks of the material planes inside s) + noise_s;
- D_s = ∂x_s/∂(parameters), by finite differences of the same helix functions that formed the differences, **at the
  cluster's own radius or z**;
- estimate of the correction = K x, K = Cov(−e, x) Cov(x, x)⁻¹; χ² = xᵀ Cov(x, x)⁻¹ x with as many degrees of freedom
  as coordinates.

**Ingredients, and where each comes from.**
- **Material: the refit's own payload**, read-only: `L1Trigger/Phase3SmartPixels/data/refit_v3/v1/material.json`
  (18 planes: the "disc-going" list of 11 cylinders and 6 discs, plus the beam pipe), the Highland formula and the kink
  propagation as in `SmartPixelsRefitV3.cc` (`highlandTheta2`, `addKink`), including its disc material scale 2.67.
- **Measurement errors: fitted here, not the refit's.** The refit's position errors depend on the cluster size,
  which is not allowed as an input. I used one error per surface and |η| bin of 0.4: the core width of the own
  clusters' differences against the true helix above 4 GeV, minus the model's scattering term (training files).
  Barrel: 5-29 µm in r-φ, 17-26 µm in z. Discs: 5-45 µm and 5-41 µm.
- **OT prior: fitted here, not the refit's seed model.** Covariance of (OT − truth) per |η| bin of 0.1 as A + B/pT²
  (robust, trimmed), on the training tracks. "Per track" variant: its variances rescaled track by track with the OT
  track's own covariance diagonal (calibrated per |η| bin).
- **Angles** (option): the cluster's cot θ and direction azimuth as two more measurements per surface, with fitted
  errors (cot θ 0.35-4.3, azimuth 0.09-2.1 rad).
- Truth is used to fit the prior and the errors on the training files, as the own-cluster label, and to evaluate.

**Three forms of the coefficients.**
- **Per track:** K computed for each track from its own cluster radii and pT (needs a matrix solve per track).
- **Fixed, present bins:** K averaged over the training tracks per |η| bin of 0.1, pT bin (4 or 8) and surface
  pattern: the same hardware as the present fit.
- **Fixed, with ladder groups:** the same plus one bit per barrel layer saying whether the cluster sits on the
  inner or the outer ladders (split at 3.1, 6.25, 10.6, 14.75 cm).
- Where a bin has fewer than 20 training tracks the fixed forms fall back to the pT-pooled set and then to the
  per-track coefficients: 6 % of tracks with the true clusters and 10 % with the ranker's choice (ladder form).
  **Those tracks are not on fixed coefficients in the numbers below.**

### Step 1, the decisive number: the true own clusters (TRUTH-ONLY ceiling) [M]

Test files; core width ± error (95 % width), µm; change against the regression-fitted coefficients with its paired
error.

| coefficients (all with the TRUE own clusters; not models) | b/c-daughter d0 | prompt z0 | displaced d0 | against regression-fitted: b/c d0 | prompt z0 | displaced d0 |
|---|---|---|---|---|---|---|
| seedlessRefit as stored (its own cluster choice) | 19.8 ± 0.7 (673) | 89.4 ± 1.1 (1502) | 365 ± 49 | | | |
| regression-fitted, two-pass (the Part C ceiling) | 23.5 ± 1.1 (264) | 96.2 ± 1.2 (781) | 462 ± 34 | — | — | — |
| **broken-line, per track, positions** | **19.5 ± 0.7 (127)** | **81.5 ± 0.8 (498)** | **193 ± 18** | −4.0 (± 0.9) | −14.7 (± 0.9) | −269 (± 23) |
| broken-line, per track, positions, per-track OT covariance diagonal | 19.5 ± 0.6 (120) | 81.5 ± 0.8 (499) | 194 ± 19 | −4.0 (± 0.9) | −14.7 (± 0.9) | −268 (± 22) |
| broken-line, per track, positions + angles | 19.4 ± 0.7 (126) | 81.6 ± 0.9 (498) | 194 ± 18 | −4.1 (± 0.8) | −14.6 (± 0.9) | −269 (± 23) |
| broken-line, fixed, present bins, 4 pT bins | 22.2 ± 0.9 (135) | 94.7 ± 0.9 (580) | 209 ± 18 | −1.4 (± 0.9) | −1.5 (± 0.9) | −253 (± 24) |
| broken-line, fixed, present bins, 8 pT bins | 22.1 ± 0.9 (137) | 94.6 ± 0.9 (578) | 210 ± 18 | −1.4 (± 0.9) | −1.7 (± 0.9) | −252 (± 24) |
| **broken-line, fixed, with ladder groups (4 pT bins)** | **19.4 ± 0.7 (143)** | **85.0 ± 0.9 (557)** | **210 ± 19** | −4.1 (± 0.8) | −11.3 (± 0.9) | −252 (± 24) |

- **There was a gap in the fit, and broken-line coefficients close it.** With the true clusters the fit reaches
  19.5 µm and 81.5 µm: at seedlessRefit's 19.8 µm in d0 and below its 89.4 µm in z0 (seedlessRefit also has its own
  wrong clusters in that number; this is a ceiling against a real refit).
- **As fixed coefficients it needs the ladder bit.** In the present bins the gain in the cores is 1.4-1.7 µm, within
  two paired errors. With one ladder bit per barrel layer the fixed tables give 19.4 µm and 85.0 µm.
- **The model's χ² behaves:** median χ² per coordinate 0.76 (a little below the 0.9 expected, so the fitted errors
  are slightly generous); with the angles 1.08.

**The contributions, separated** (ceiling, core widths in µm):

| step | b/c-daughter d0 | prompt z0 | displaced d0 | what it shows |
|---|---|---|---|---|
| regression-fitted, two-pass | 23.5 | 96.2 | 462 | start |
| model-based coefficients in the same bins (no fit to the training population, every pattern covered) | 22.2 | 94.7 | 209 | the cores hardly move; **displaced tracks and the tails do** (95 % width of b/c-daughter d0 264 → 135 µm, of prompt z0 781 → 580 µm) |
| finer pT weighting (8 bins instead of 4) | 22.1 | 94.6 | 210 | nothing |
| the cluster radius: ladder groups | 19.4 | 85.0 | 210 | **the gain in the cores** |
| the cluster radius exactly, per track | 19.5 | 81.5 | 193 | 3.5 µm more in z0 |
| OT prior per track (covariance diagonal) | 19.5 | 81.5 | 194 | nothing |
| the angles as measurements | 19.4 | 81.6 | 194 | nothing (placeholders with errors of 0.1-4; machinery only, no detector conclusion) |

- Of the coordinator's four suspects, the one that matters for the cores is none of them: it is **geometry**. The
  clusters of one barrel layer sit at radii up to 30 % apart, and a coefficient set per layer cannot know which. My
  two-pass radius correction recovered part of it; the ladder bit recovers nearly all.
- The **population** effect is real but shows in the displaced tracks and the tails, not the cores: least squares on
  a 89 % prompt training sample, with trimming and with no coefficients at all for rare surface patterns (those
  tracks kept the OT track), is what cost displaced tracks 250 µm.

### Step 2: with the two-step ranker's choices [M]

Two-step form, slots 8 / 4 / 8 / 4, threshold 0.1 (†). Core width ± error (95 % width), µm; change against the
regression-fitted fit with the same choices, paired error.

| ranker | fit coefficients | b/c-daughter d0 | prompt z0 | displaced d0 | against regression-fitted: b/c d0 | prompt z0 | displaced d0 |
|---|---|---|---|---|---|---|---|
| — | seedlessRefit as stored | 19.8 ± 0.7 (673) | 89.4 ± 1.1 (1502) | 365 ± 49 | | | |
| 20 trees × depth 3 | regression-fitted (Part B, top choice) | 27.9 ± 1.6 (890) | 109.6 ± 1.6 (3374) | 800 ± 63 | — | — | — |
| 20 trees × depth 3 | broken-line, per track | 24.4 ± 1.3 (1008) | 93.8 ± 1.2 (3254) | 962 ± 76 | −3.5 (± 1.0) | −15.8 (± 1.0) | +162 (± 47) |
| 20 trees × depth 3 | broken-line, fixed, present bins | 27.2 ± 1.5 (1047) | 107.5 ± 1.4 (3227) | 978 ± 82 | −0.7 (± 1.2) | −2.0 (± 1.1) | +178 (± 50) |
| 20 trees × depth 3 | **broken-line, fixed, with ladder groups** | 24.8 ± 1.5 (1024) | 98.2 ± 1.3 (3256) | 979 ± 81 | −3.0 (± 1.0) | −11.3 (± 1.1) | +180 (± 49) |
| 50 trees × depth 4 | regression-fitted (Part B, top choice) | 26.2 ± 1.5 (513) | 102.7 ± 1.5 (2111) | 670 ± 50 | — | — | — |
| 50 trees × depth 4 | broken-line, per track | 22.0 ± 1.1 (522) | 87.8 ± 1.0 (1319) | 731 ± 78 | −4.2 (± 0.9) | −14.9 (± 1.1) | +61 (± 44) |
| 50 trees × depth 4 | broken-line, fixed, present bins | 24.6 ± 1.3 (526) | 100.3 ± 1.1 (1352) | 734 ± 76 | −1.6 (± 1.0) | −2.4 (± 1.1) | +64 (± 41) |
| 50 trees × depth 4 | **broken-line, fixed, with ladder groups** | **22.0 ± 1.4 (531)** | **92.0 ± 1.0 (1333)** | 735 ± 77 | −4.2 (± 1.0) | −10.7 (± 1.1) | +65 (± 42) |

- **The gain carries over to the ranker's choices in full:** 4 µm in b/c-daughter d0 and 11-15 µm in prompt z0.
  The two-step 50 trees × depth 4 ranker with fixed ladder-group coefficients and the top choice only is at 22 µm and 92 µm:
  1.11 × and 1.03 × seedlessRefit. The 95 % width of prompt z0 (1,333 µm) is below seedlessRefit's (1,502 µm).
- **Displaced tracks get worse with the top choice only** (+61 to +180 µm). A first-principles fit believes its
  clusters to their modelled 5-30 µm; a wrong cluster on IL1 then pulls harder than it did in the regression-fitted
  fit, whose coefficients were blunted by exactly such tracks. The broken-line fit needs the ejection (step 3).

### Step 3: ejecting a cluster on a statistical footing [M]

Inner top, second or skip (top-ranked, second-ranked or no cluster on each of the two innermost surfaces; 9 fits). Per-track
broken-line coefficients unless stated. The rule fixed before the run: lowest χ² + 9.21 × (surfaces left empty),
9.21 = the 99 % point of a χ² with 2 degrees of freedom.

| ranker | fit and choice rule | b/c-daughter d0 | prompt z0 | displaced d0 | own cluster kept on IL1 | wrongly offered IL1 cluster left out | own top choice on IL1 dropped |
|---|---|---|---|---|---|---|---|
| — | seedlessRefit as stored | 19.8 ± 0.7 | 89.4 ± 1.1 (1502) | 365 ± 49 | 0.924 | (see below) | |
| 20 trees × depth 3 | regression-fitted, price 100 † (follow-up 1) | 26.7 ± 1.6 | 106.4 ± 1.6 (2882) | 625 ± 44 | 0.927 | 13.6 % | 0.4 % |
| 20 trees × depth 3 | broken-line, price 100 † | 21.7 ± 0.9 | 89.2 ± 1.0 (1747) | 541 ± 56 | 0.922 | 46.6 % | 1.0 % |
| 20 trees × depth 3 | **broken-line, χ² + 9.21 per empty surface** | 22.8 ± 1.0 | 99.8 ± 1.3 (2538) | 454 ± 60 | 0.866 | 74.0 % | 7.1 % |
| 20 trees × depth 3 | broken-line fixed (present bins), χ² + 9.21 | 27.8 ± 1.4 | 125.8 ± 1.9 (2640) | 476 ± 59 | 0.799 | 74.6 % | 14.0 % |
| 50 trees × depth 4 | regression-fitted, price 100 † (follow-up 1) | 25.0 ± 1.5 | 101.8 ± 1.5 (2091) | 620 ± 46 | 0.942 | 6.6 % | 0.2 % |
| 50 trees × depth 4 | **broken-line, price 100 †** | **20.5 ± 0.8** | **85.6 ± 1.0 (881)** | 485 ± 61 | 0.938 | 32.3 % | 0.8 % |
| 50 trees × depth 4 | **broken-line, χ² + 9.21 per empty surface** | 22.0 ± 1.0 | 95.0 ± 1.2 (1564) | **399 ± 56** | 0.882 | 62.8 % | 6.6 % |
| 50 trees × depth 4 | broken-line fixed (present bins), χ² + 9.21 | 26.9 ± 1.4 | 119.7 ± 1.7 (1693) | 426 ± 55 | 0.815 | 63.9 % | 13.5 % |

Change against "regression-fitted, price 100", with the paired error:

| ranker | rule | b/c-daughter d0 | prompt z0 | displaced d0 |
|---|---|---|---|---|
| 20 trees × depth 3 | broken-line, price 100 | −5.0 (± 1.1) | −17.2 (± 1.1) | −84 (± 34) |
| 20 trees × depth 3 | broken-line, χ² + 9.21 | −3.9 (± 1.2) | −6.6 (± 1.1) | −171 (± 39) |
| 50 trees × depth 4 | broken-line, price 100 | −4.6 (± 1.1) | −16.2 (± 1.1) | −135 (± 35) |
| 50 trees × depth 4 | broken-line, χ² + 9.21 | −3.0 (± 1.1) | −6.7 (± 1.0) | −221 (± 35) |

Tracks with no own cluster on IL1 (3,330 crossings by matched test tracks), share with IL1 left empty at the end:

| | seedlessRefit | regression-fitted, price 100 | broken-line, price 100 | broken-line, χ² + 9.21 |
|---|---|---|---|---|
| 50 trees × depth 4 (a cluster is offered in 831 of them, 603 on displaced tracks) | 73.4 % | 76.7 % | 83.1 % | 90.7 % |
| 20 trees × depth 3 (offered in 1,353, 1,027 on displaced tracks) | 73.4 % | 64.9 % | 78.3 % | 89.4 % |
| own cluster exists on IL1 but nothing attached / own top choice dropped | 5.0 % | 0.2-0.4 % | 0.8-1.0 % | 6.6-7.1 % |

- **A proper χ² does what the hand-set price could not:** with the same price of 100 the broken-line χ² ejects 32 %
  (50 trees × depth 4) and 47 % (20 trees × depth 3) of the wrongly offered IL1 clusters instead of 7 % and 14 %, at under 1 % of own
  clusters dropped, and it leaves IL1 empty more often than seedlessRefit does when there is nothing to attach.
  Result: **20.5 µm, 85.6 µm and 485 µm** (50 trees × depth 4): at seedlessRefit in b/c-daughter d0, below it in prompt z0
  (core and 95 % width), and 120 µm above it for displaced tracks.
- **The rule from the model alone (9.21) ejects too much.** It is the best for displaced tracks (399 and 454 µm;
  seedlessRefit 365 ± 49) and it ejects 63-74 % of the wrong offers, but it drops 6.6-7.1 % of own top choices where
  the model says 1 %, and prompt z0 pays 9-11 µm against the price of 100. The χ² of true combinations has longer
  tails than a χ² distribution: the own-cluster differences are not Gaussian beyond their core.
- **On fixed coefficients without the ladder bit the χ² is too blunt for this** (13-14 % of own top choices
  dropped). The ejection was not run on the ladder-group tables.
- The second-best option alone (inner top or second) adds little on top of the broken-line fit: −0.3 to −1.2 µm in d0,
  −2.1 to −3.6 µm in z0, and 30-40 % in the 95 % width of prompt z0.

### Verdicts against the lines declared before the run

| declared test | verdict | numbers |
|---|---|---|
| "Closes part of the gap": the ceiling improves by more than twice the paired error in b/c-daughter d0 or prompt z0, the other not worse | **met**, per track and as fixed tables with ladder groups; **not met** as fixed tables in the present bins | −4.0 ± 0.9 and −14.7 ± 0.9; −4.1 ± 0.8 and −11.3 ± 0.9; −1.4 ± 0.9 and −1.7 ± 0.9 |
| "Closes the gap": the ceiling within twice the paired error of seedlessRefit in both | **met** | 19.5 ± 0.7 against 19.8; 81.5 ± 0.8 against 89.4 (below it) |
| "Helps displaced tracks": better by more than twice the paired error at the ceiling AND with the ranker's top choice | **not met**: yes at the ceiling, no with the top choice | −269 ± 23; +61 ± 44 (50 trees × depth 4), +162 ± 47 (20 trees × depth 3) |
| "The statistical leave-out rule is better than the fixed price": displaced d0 better by more than twice the paired error against the regression-fitted fit with price 100, neither headline worse | **met as declared** | −221 ± 35 and −171 ± 39; headlines −3.0 to −3.9 and −6.6 to −6.7 |
| the same rule against the broken-line fit with the price of 100 (not the declared reference) | better for displaced tracks, worse for prompt z0 | 399 against 485 µm; 95.0 against 85.6 µm |

### Cost [E]

- **Hardware: the same as the present fit, and cheaper.** The fixed broken-line coefficients need one pass:
  10 k multiplications (37 at the mean of 3.7 surfaces, 80 at 8) instead of the two-pass 26 k (97, 208). The ladder
  bit is one comparison of the cluster's module identity per barrel layer, and it replaces the radius correction.
  The χ² is the same quadratic form as before (n² + n).
- **Coefficient sets** (each with at least 20 training tracks): 420 with 4 pT bins, 579 with 8, **985 with ladder
  groups and 4 pT bins**, plus 238 pT-pooled fall-back sets. A set holds at most 80 fit coefficients and 136 χ²
  coefficients: under 4 kbit at 18 bits, so under 4 Mbit for 985 sets. The regression-fitted fit had 312 sets.
- **Unlike the regression-fitted coefficients, these need no training tracks per set**: a set can be computed from
  the model for any |η|, pT, pattern and ladder combination, so the 6-10 % of tracks that fell back to per-track
  coefficients here can be given sets. That was not done.
- **Per-track coefficients need a matrix solve**: building the 16 × 16 covariance of the coordinates (about 6,800
  multiplications) and solving it (about 1,400 more and 16 divisions), sequential. Not a hardware baseline; the
  fixed tables with ladder groups are, and they keep the d0 gain and three quarters of the z0 gain.
- **Per-track use of the OT covariance would force that matrix solve and buys nothing** (19.5 and 81.5 µm with or
  without).

### What is not done in follow-up 2

- The leave-out rules on the ladder-group tables; a penalty between 9.21 and 100, or a χ² probability with a
  heavier-tailed model (the settings were frozen).
- Sets from the model for the bins without training tracks; a pT-continuous table; radius as a continuous input.
- The refit's own position errors and seed covariance model (I fitted both instead); checking the material payload
  against the simulation beyond the χ² per coordinate.
- The General Broken Lines paper had not been opened when this section was written; it has been since (see "What
  the General Broken Lines paper says" in the next section).

## Follow-up 2, continued: the complete hardware-form line

The physicist's rulings applied here: broken-line coefficients with the ladder bit are the fit of the rank-then-fit
form (the regression-fitted fit stays as a comparison line); the ejection price is to lie between the model's 9.21
and the frozen 100. Code: `fu3.py`; numbers: `eval/fu3_results.json`, log `logs/fu3_full.log` on WDMac.

### What the General Broken Lines paper says [looked up]

C. Kleinwort, "General Broken Lines as advanced track fitting method", arXiv:1201.4320 (DESY 12-011; DOI
10.1016/j.nima.2012.01.024), read as the ar5iv HTML version through a summarising fetch (I could not extract the PDF
text locally).
- **Section 4.1, "Mathematical equivalence":** a broken-lines fit with an external seed and one measurement is
  "equivalent to the filtering step of a Kálmán filter in the weighted mean formalism"; the fit's covariance then
  corresponds to the filter's, and the external seed to the filter's prediction.
- **Section 4.2, "Computational difference":** the Kalman filter is sequential with 5 × 5 matrix operations per
  step; the broken-lines fit solves all measurements and scatterers at once, with a bordered band matrix and a cost
  linear in the number of measurements.
- So the equivalence the paper states is step by step (seed plus measurement = one filter step), from which the
  equivalence of the whole fit follows for the same linear model. What I built is that linear model's solution
  written as fixed coefficients; I did not use the paper's own formalism or software.

### 1. Model-computed coefficient sets: no track on per-track coefficients [M]

- A bin (|η| 0.1, pT bin, surface pattern, ladder bits) with fewer than 20 training tracks now gets a set computed
  from the model at the bin centre: the two ladder-group radii per barrel layer (2.78 / 3.30, 5.91 / 6.42,
  10.23 / 10.75, 14.42 / 14.93 cm), the nominal disc positions, pT 2.4, 3.8, 6.8 or 15 GeV, both charges averaged.
- **Sets stored: 985 from training tracks + 6,154 computed from the model = 7,139.** Most of the computed ones
  serve the unusual surface patterns that inner top, second or skip creates. At up to 216 numbers of 18 bits per set that
  is at most 28 Mbit; at the mean of 3.7 surfaces about 9 Mbit [E].
- 15.2 % of the matched test tracks (true clusters) sit in such bins. On them, all-matched core widths: d0 30.5 µm
  per track against 31.8 µm with the computed set; z0 58.3 against 62.8 µm. The computed sets cost 4-8 % there.
- The ceiling with every track on fixed sets: **20.2 ± 0.9 µm, 85.6 ± 0.9 µm, 215 ± 21 µm** (b/c-daughter d0,
  prompt z0, displaced d0). With the per-track fall-back it was 19.4, 85.0, 210; per track 19.5, 81.5, 193.

### 2. Ejection on the fixed tables: the curve on the validation file, then the test files once [M]

Inner top, second or skip (top-ranked, second-ranked or empty on each of the two innermost layers; 9 combinations), fixed ladder-bit tables,
kept combination = lowest χ² + price × (surfaces left empty). **Validation file (TTbar 8) only:**

| price | 20 trees × depth 3: b/c d0 | prompt z0 | displaced d0 | wrong IL1 offers left out | own IL1 top choices dropped | 50 trees × depth 4: b/c d0 | prompt z0 | displaced d0 | wrong IL1 offers left out | own IL1 top choices dropped |
|---|---|---|---|---|---|---|---|---|---|---|
| 9.21 (model) | 26.3 | 120.3 | 382 | 74.0 % | 13.1 % | 24.2 | 115.5 | 352 | 64.2 % | 12.6 % |
| 12 | 25.2 | 111.9 | 388 | 70.7 % | 9.9 % | 23.8 | 106.9 | 353 | 60.5 % | 9.4 % |
| **16 (pick)** | 23.5 | 105.5 | 407 | 67.8 % | 7.2 % | 22.8 | 100.9 | 381 | 57.9 % | 6.6 % |
| 20 | 24.6 | 102.5 | 427 | 64.8 % | 5.7 % | 23.0 | 98.4 | 422 | 55.7 % | 5.2 % |
| 30 | 24.3 | 99.0 | 443 | 60.0 % | 3.7 % | 22.9 | 95.5 | 418 | 47.9 % | 3.4 % |
| 50 | 23.5 | 96.5 | 462 | 53.1 % | 2.1 % | 22.6 | 93.8 | 424 | 39.3 % | 1.8 % |
| 75 | 23.6 | 95.2 | 491 | 49.3 % | 1.5 % | 22.6 | 92.5 | 431 | 35.3 % | 1.2 % |
| 100 (frozen) | 23.3 | 94.8 | 506 | 45.6 % | 1.1 % | 22.7 | 92.2 | 445 | 31.7 % | 0.9 % |
| 150 | 23.1 | 94.6 | 515 | 41.8 % | 0.9 % | 22.6 | 91.7 | 460 | 27.0 % | 0.7 % |
| 200 | 22.7 | 94.3 | 542 | 40.0 % | 0.7 % | 22.6 | 91.5 | 462 | 24.7 % | 0.5 % |

(Core widths in µm on the validation file.)

- **The curve is a plain trade:** a lower price leaves out more wrong IL1 offers (25 % → 64 % for 50 trees × depth 4) and
  drops more own clusters (0.5 % → 12.6 %); displaced d0 falls (462 → 352 µm) while prompt z0 rises (91.5 →
  115.5 µm). b/c-daughter d0 is nearly flat above 16.
- **The pick by the rule fixed beforehand** (minimum, among 12-75, of the sum of the three widths in units of
  seedlessRefit's on this file): **16 for both rankers.** The sum is shallow: 3.59-3.71 for the 50 trees × depth 4 ranker across
  12-75, and its displaced term rests on about 2,000 tracks, so 16 against 30 or 50 is not a sharp preference.

**Test files, quoted once** (core width ± error with the 95 % width in brackets, µm):

| ranker | fit and rule | b/c-daughter d0 | prompt z0 | displaced d0 | own kept on IL1 | wrong IL1 offers left out | own IL1 top choices dropped |
|---|---|---|---|---|---|---|---|
| — | seedlessRefit as stored | 19.8 ± 0.7 (673) | 89.4 ± 1.1 (1502) | 365 ± 49 (8481) | 0.924 | | |
| 20 trees × depth 3 | regression-fitted, top choice (Part B) | 27.9 ± 1.6 (890) | 109.6 ± 1.6 (3374) | 800 ± 63 (9254) | 0.924 | — | — |
| 20 trees × depth 3 | ladder-bit tables, top choice | 25.1 ± 1.4 (1008) | 98.8 ± 1.3 (3248) | 967 ± 79 (10224) | 0.924 | — | — |
| 20 trees × depth 3 | ladder-bit tables, inner top or second | 24.0 ± 1.3 (909) | 94.5 ± 1.1 (2021) | 925 ± 76 (10065) | 0.930 | — | — |
| 20 trees × depth 3 | ladder-bit tables, inner top, second or skip, price 100 † | 22.9 ± 1.1 (763) | 94.2 ± 1.1 (1909) | 548 ± 56 (10277) | 0.919 | 47.4 % | 1.2 % |
| 20 trees × depth 3 | ladder-bit tables, inner top, second or skip, 9.21 | 25.5 ± 1.4 (729) | 120.0 ± 2.3 (2719) | 466 ± 54 (10181) | 0.808 | 74.7 % | 13.1 % |
| 20 trees × depth 3 | **ladder-bit tables, inner top, second or skip, price 16 (chosen on the validation file)** | 23.5 ± 1.1 (706) | 104.7 ± 1.5 (2599) | 492 ± 54 (10181) | 0.863 | 68.7 % | 7.2 % |
| 50 trees × depth 4 | regression-fitted, top choice (Part B) | 26.2 ± 1.5 (513) | 102.7 ± 1.5 (2111) | 670 ± 50 (9000) | 0.941 | — | — |
| 50 trees × depth 4 | ladder-bit tables, top choice | 22.8 ± 1.3 (539) | 92.6 ± 1.0 (1394) | 742 ± 78 (10350) | 0.941 | — | — |
| 50 trees × depth 4 | ladder-bit tables, inner top or second | 22.4 ± 1.2 (510) | 90.5 ± 1.0 (972) | 718 ± 80 (10028) | 0.944 | — | — |
| 50 trees × depth 4 | ladder-bit tables, inner top, second or skip, price 100 † | 21.4 ± 1.0 (537) | 91.0 ± 1.0 (1035) | 473 ± 56 (9821) | 0.935 | 34.4 % | 1.0 % |
| 50 trees × depth 4 | ladder-bit tables, inner top, second or skip, 9.21 | 24.7 ± 1.3 (633) | 112.8 ± 1.8 (1844) | 426 ± 50 (9697) | 0.825 | 64.3 % | 12.6 % |
| 50 trees × depth 4 | **ladder-bit tables, inner top, second or skip, price 16 (chosen on the validation file)** | 22.6 ± 1.1 (603) | 99.4 ± 1.4 (1698) | 452 ± 53 (9722) | 0.880 | 56.4 % | 6.7 % |

Change against "regression-fitted, top choice" (paired error), µm:

| ranker | variant | b/c-daughter d0 | prompt z0 | displaced d0 |
|---|---|---|---|---|
| 20 trees × depth 3 | top choice | −2.8 (± 1.1) | −10.8 (± 1.1) | +167 (± 49) |
| 20 trees × depth 3 | inner top or second | −3.8 (± 1.0) | −15.0 (± 1.1) | +126 (± 49) |
| 20 trees × depth 3 | inner top, second or skip, price 100 | −4.9 (± 1.2) | −15.4 (± 1.1) | −252 (± 44) |
| 20 trees × depth 3 | inner top, second or skip, 9.21 | −2.3 (± 1.3) | +10.4 (± 1.6) | −333 (± 45) |
| 20 trees × depth 3 | inner top, second or skip, price 16 | −4.3 (± 1.2) | −4.9 (± 1.2) | −308 (± 45) |
| 50 trees × depth 4 | top choice | −3.3 (± 0.9) | −10.1 (± 1.1) | +72 (± 43) |
| 50 trees × depth 4 | inner top or second | −3.8 (± 1.0) | −12.2 (± 1.1) | +48 (± 49) |
| 50 trees × depth 4 | inner top, second or skip, price 100 | −4.7 (± 1.1) | −11.7 (± 1.1) | −197 (± 34) |
| 50 trees × depth 4 | inner top, second or skip, 9.21 | −1.5 (± 1.2) | +10.1 (± 1.3) | −245 (± 34) |
| 50 trees × depth 4 | inner top, second or skip, price 16 | −3.5 (± 1.2) | −3.3 (± 1.1) | −218 (± 35) |

- **On the fixed tables the model's 9.21 is too low:** it drops 13 % of own IL1 clusters and prompt z0 goes to
  113-120 µm, worse than the regression-fitted fit.
- **Price 16 against price 100 on the test files:** displaced d0 452 against 473 µm (50 trees × depth 4) and 492 against 548 µm
  (20 trees × depth 3), for 8-10 µm more in prompt z0 and 1 µm in b/c-daughter d0. The validation pick buys displaced tracks
  little and costs prompt z0; the frozen 100 gives the better headline line. Both are reported; I did not choose
  between them on the test files.
- With the price of 100 the hardware-form line is **21.4 µm, 91.0 µm, 473 µm** for the 50 trees × depth 4 ranker (1.08 ×,
  1.02 × and 1.30 × seedlessRefit) and 22.9, 94.2, 548 µm for the 20 trees × depth 3 one; the 95 % width of prompt z0 is 1,035
  and 1,909 µm against seedlessRefit's 1,502.

### 3. Why the true combinations' χ² has longer tails than a χ² distribution [M]

True own clusters, matched test tracks: share with a χ² probability below 1 % (a χ² distribution gives 1 %), and
the median χ² per coordinate.

| | all | 1 surface | 2 | 3 | 4 | 5 | 6 | pT 2-3 GeV | pT above 10 GeV | prompt | displaced |
|---|---|---|---|---|---|---|---|---|---|---|---|
| per-track coefficients: P < 1 % | 10.8 % | 37.3 % | 19.0 % | 9.5 % | 9.4 % | 12.9 % | 20.2 % | 10.4 % | 15.6 % | 10.7 % | 12.8 % |
| per-track: median χ² per coordinate | 0.76 | 1.95 | 0.64 | 0.66 | 0.75 | 0.80 | 0.92 | 0.76 | 0.81 | 0.75 | 0.77 |
| fixed ladder-bit tables: P < 1 % | 18.2 % | 37.9 % | 19.6 % | 11.7 % | 13.6 % | 31.7 % | 40.9 % | 17.8 % | 20.8 % | 18.3 % | 18.1 % |
| fixed tables: median χ² per coordinate | 0.96 | 2.08 | 0.68 | 0.73 | 0.87 | 1.46 | 1.77 | 0.96 | 0.92 | 0.96 | — |

- **The tails are there with per-track coefficients too** (10.8 % below 1 %), so bin averaging is not their main
  source. It adds to them: 18.2 % on the fixed tables, mostly on tracks with 5 or 6 surfaces (32-41 % against
  13-20 %), where the radius spread inside a ladder group accumulates.
- **They are largest where the fit has least to compare with** (one surface: 37 %, median χ² per coordinate 1.95).
  With one surface the χ² is the cluster's distance from the OT projection in units of the OT prior. So the main
  source is the **OT track's errors, which are not Gaussian**: the prior was fitted to their core, and their tails
  (the centimetre-scale z0 tail of the occupancy study) are outside it.
- **Not scattering:** scattering tails would be worst at low momentum, and the share is higher above 10 GeV (15.6 %)
  than at 2-3 GeV (10.4 %).
- The fitted measurement errors are, if anything, generous in the core (median χ² per coordinate 0.64-0.80 for 2-5
  surfaces, where 0.8-0.9 is expected). A measurement-error tail cannot be separated from the prior's tail with
  this diagnostic.

### 4. The plain second-best case (inner top or second) on the fixed tables, and its multiplications

- Measured (table above): against the top choice, b/c-daughter d0 −0.4 to −1.1 µm, prompt z0 −2.1 to −4.3 µm,
  and the 95 % width of prompt z0 3,248 → 2,021 µm (20 trees × depth 3) and 1,394 → 972 µm (50 trees × depth 4). Displaced tracks hardly
  move (−24 to −42 µm).
- **Multiplications with the one-pass fit** [E]. A candidate's contribution to the five parameters is 10
  multiplications, formed once; the 4 fits then need only additions. **There is no per-combination term any more**
  (the two-pass radius correction, which could not be shared, is gone).

  | per pipeline | at the mean k = 3.7 surfaces | at k = 8 |
  |---|---|---|
  | top choice only: fit, 10 k (no χ² needed) | 37 | 80 |
  | inner top or second: 4 fits, 10 (k + 2) | 57 | 100 |
  | inner top or second: 4 χ² values, n_o² + 5 n_o + 44 with n_o = 2 (k − 2) | 73 | 248 |
  | **inner top or second, total** | **130** | **348** |
  | inner top, second or skip: 9 fits, 40 k (four surface patterns, shared within each) | 148 | 320 |
  | inner top, second or skip: 9 χ² values, 4 n_o² + 12 n_o + 72 | 159 | 792 |
  | **inner top, second or skip, total** | **about 310** | **about 1,110** |

  Add the step-1 fit (38-52 with the regression-fitted two-pass fit used there; 15-20 if it also becomes one-pass)
  and about 40 for the projection update.
- Ranker cost unchanged. Comparators and clocks as in follow-up 1: about 10-13 clocks more than the top choice.

### Which files have played which role in this study

- **TTbar files 4 and 6: never read**, by any script (the path function refuses them).
- **TTbar 1, 2, 3, 5, 7: training.** Regression forests (Part A), both steps' scoring forests, the narrowed windows,
  the fitted OT prior and measurement errors, the coefficient tables. TTbar 1, 2, 3, 5 also sized the OT-only
  windows in the earlier occupancy study.
- **TTbar 8: validation.** Learning rates and the loss settings of Part A; the score threshold and the leave-out
  price of Part C; the price scan above.
- **TTbar 9 and 10: test.** Every quoted result. They were never used to train, and no value was chosen on them, but
  they have been looked at many times, and three decisions were made after seeing their numbers:
  1. the score threshold was introduced (its value 0.1 was then chosen on TTbar 8);
  2. the leave-out option was introduced (its price 100 was then chosen on TTbar 8);
  3. the two-pass radius correction, the ladder bit and the model-computed sets were each added after a test-file
     number showed the need. These are design steps, not tuned numbers, but they were not made blind.
  Also: the slot counts 8 / 4 / 8 / 4 were my choice after the Part B occupancy tables, which include the test
  files.
- **H→ττ study-tier files 1, 2, 3, 4, 5: used for coefficients only** (the regression-fitted coefficient sets, the
  fitted OT prior and errors, the training-track part of the broken-line tables). Not used for any forest, any
  choice or any quoted result.
- **H→ττ files 7 and 8: processed, never used.** Input tables, candidate lists and ranker scores exist for them
  (the scripts loop over all files), but no number from them has been printed, looked at or used.
- **Since the mixed run (06:09 onward):** H→ττ 1, 2, 3 are training files, H→ττ 4 is a validation file and H→ττ 5 a
  test file that has now been looked at. For the mixed chain H→ττ 4 and 5 contributed to no forest and no table.
- **What an untouched check would need.** H→ττ 7 and 8 (100 events) are clean today in every sense: no training, no
  choice, no number seen. They are a different population from TTbar, so they check robustness rather than repeat
  the TTbar test. A protected TTbar file released by the physicist would be the like-for-like untouched check.
  H→ττ 1-5 are not clean for the coefficient tables.

### Proposed H→ττ roles for the mixed retraining (stated before any mixed training)

**Outcome:** the coordinator chose the alternative below (H→ττ 1, 2, 3 training, 4 validation, 5 test; 7 and 8
untouched). The run is reported in the next section. The text below is the proposal as it was written.

The physicist asks for H→ττ files in training, validation and test. Proposal, to be confirmed or changed:

| role | TTbar (unchanged) | H→ττ | note |
|---|---|---|---|
| training: forests of both steps, windows, prior, errors, coefficient tables | 1, 2, 3, 5, 7 | 1, 2, 3, 4 | H→ττ 1-4 were coefficient files already |
| validation: every choice, including the in-between ejection price | 8 | 5 | H→ττ 5 leaves the coefficient sample; all tables are re-derived without it |
| test: quoted once per sample and combined | 9, 10 | 7, 8 | H→ττ 7 and 8 are the clean ones; this spends them |

- This spends the only clean files. If the physicist prefers to keep H→ττ 7 and 8 untouched as the final check, the
  alternative is H→ττ 1, 2, 3 training, 4 validation, 5 test, with every coefficient table re-derived without 4
  and 5; H→ττ 5 is then "not trained on" but its events did shape earlier coefficient tables that informed design
  choices.
- Memory: the forests are trained one surface at a time on at most 800,000 clusters, so adding H→ττ changes the
  mixing fraction, not the peak; the fraction will be stated (about 30 % H→ττ tracks if all are kept).
- **Not started.** Estimated 2.5-3.5 hours [E] (both rankers and both steps retrained, windows and candidates
  rebuilt, tables per sample and combined, the TTbar-only against mixed comparison on the same test tracks). That
  is beyond the 2-hour line, so I hand back first.

## Mixed training with H→ττ files

Asked for by the physicist: H→ττ is a different population from TTbar. Code: `drb.py` (the role switch
`DRB_SPLIT=mixed`), `rank.py`, `partb.py`, `fu4.py`; numbers: `eval/fu4_results_rkmx_out_d3_n20c.json`,
`eval/fu4_results_rkmx_out_d4_n50c.json`, `eval/fu4_previous_chain.json`; logs `logs/mixed_chain.log`,
`logs/fu4_*.log` on WDMac. Rules and roles were written into "Pre-declared criteria" at 06:09 CST, before the first
mixed training (06:09:20).

### Roles, and what was re-derived

| role | TTbar | H→ττ |
|---|---|---|
| training | 1, 2, 3, 5, 7 (500 events) | 1, 2, 3 (150 events) |
| validation | 8 (100 events) | 4 (50 events) |
| test | 9, 10 (200 events) | 5 (50 events) |
| untouched | 4, 6 (protected, never read) | 7, 8 (no mixed script opens them; no output file of the mixed run exists for them) |

- **Everything the mixed chain is tested with was derived again from the training files only:** the scoring forests
  of step 1 and step 2, the narrowed windows, the fitted OT prior and measurement errors, the regression-fitted
  coefficient sets and the broken-line ladder-bit tables. **H→ττ 4 and 5 contributed to none of them.** (They had
  contributed to the earlier coefficient tables; those are not used in the mixed chain.)
- **Mixing fractions.** Coefficients, prior and errors: 117,781 matched training tracks, 26,248 of them (22 %) from
  H→ττ. Forests: at most 800,000 clusters per surface as before, thinned file by file, which gives H→ττ 38 % of the
  IL1 clusters (300,511 of 799,449), 26 % on ID1 and 22-23 % on the other surfaces.
- **Memory:** unchanged method (one surface at a time). Peaks 0.85-0.86 GB for the forests.
- Broken-line tables: 915 sets from training tracks, about 5,900-6,200 computed from the model.
- Slots 8 / 4 / 8 / 4, score threshold 0.1 (†), fixed ladder-bit tables: as in the hardware-form line.

### The two populations [M]

Test samples.

| | TTbar 9, 10 | H→ττ 5 |
|---|---|---|
| events | 200 | 50 |
| OT tracks per event | 191 | 166 |
| matched | 98.4 % | 98.5 % |
| median pT; share above 5 GeV; above 10 GeV | 2.54 GeV; 9.8 %; 3.2 % | 2.49 GeV; 6.5 %; 2.0 % |
| share at \|η\| > 1.3 | 47 % | 48 % |
| tracks from the hard interaction | 15.1 % | 8.1 % |
| b/c-hadron daughters | 3.8 % (1,429 tracks) | 0.3 % (**25 tracks**) |
| displaced (production radius above 1 mm) | 10.8 % (4,060) | 8.8 % (720) |
| matched tracks with an own cluster on IL1 | 90.3 % | 90.7 % |
| step-1 class 0 / 1 / 2 | 0.149 / 0.238 / 0.612 | 0.148 / 0.244 / 0.608 |
| seedlessRefit: prompt z0 / displaced d0, core width | 89.4 ± 1.1 / 365 ± 49 µm | 92.0 ± 2.4 / 741 ± 132 µm |

- **Where they differ:** H→ττ has fewer and softer hard-interaction tracks (half the share, a third fewer above
  5 GeV), almost no b/c daughters, and displaced tracks that are harder for every method (seedlessRefit is twice as
  wide on them as in TTbar).
- **Where they do not:** occupancy-related quantities (own cluster on IL1, step-1 classes, the |η| mix) are the same;
  both are 200-pileup events and most tracks are pileup.
- **Not measured:** the track multiplicity near jets and taus, and the share of events with a wrong or displaced
  vertex. My tables hold no jets, taus or vertex; these need the nano's jet and vertex tables.
- **b/c-daughter d0 cannot be quoted for H→ττ** (25 tracks). I give prompt d0 in its place where useful.

### Own-cluster rates per sample [M]

Step 2 (two-step form), top-ranked cluster is the own one; seedlessRefit's attached cluster in brackets. Same
denominator as before.

| ranker, sample | IL1 all | \|η\| < 0.1 | 0.3-0.5 | 0.7-0.9 | 1.3-1.5 | 1.7-1.9 | 2.1-2.3 | ≥ 2.3 | IL2 all | ID1 all | ID2 all |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 50 trees × depth 4, TTbar | 0.946 (0.924) | 0.969 (0.961) | 0.970 (0.956) | 0.960 (0.949) | 0.924 (0.900) | 0.922 (0.910) | 0.940 (0.886) | 0.936 (0.887) | 0.959 (0.937) | 0.957 (0.920) | 0.953 (0.922) |
| 50 trees × depth 4, H→ττ | 0.947 (0.923) | 0.970 (0.960) | 0.960 (0.944) | 0.975 (0.944) | 0.915 (0.898) | 0.936 (0.900) | 0.929 (0.868) | 0.944 (0.905) | 0.963 (0.943) | 0.960 (0.920) | 0.953 (0.917) |
| 20 trees × depth 3, TTbar | 0.934 (0.924) | 0.968 (0.961) | 0.967 (0.956) | 0.960 (0.949) | 0.893 (0.900) | 0.904 (0.910) | 0.924 (0.886) | 0.915 (0.887) | 0.950 (0.937) | 0.949 (0.920) | 0.948 (0.922) |
| 20 trees × depth 3, H→ττ | 0.935 (0.923) | 0.967 (0.960) | 0.963 (0.944) | 0.968 (0.944) | 0.875 (0.898) | 0.906 (0.900) | 0.920 (0.868) | 0.947 (0.905) | 0.957 (0.943) | 0.950 (0.920) | 0.947 (0.917) |

Step 1's surfaces (one-stage rankers, top-1; nearest cluster and seedlessRefit for reference), all |η|:

| sample | surface | nearest is own | seedlessRefit | 20 trees × depth 3 | 50 trees × depth 4 |
|---|---|---|---|---|---|
| TTbar | IL3 / IL4 / ID3 / ID4 | 0.937 / 0.969 / 0.878 / 0.910 | 0.959 / 0.976 / 0.926 / 0.921 | 0.974 / 0.977 / 0.945 / 0.919 | 0.977 / 0.979 / 0.956 / 0.932 |
| H→ττ | IL3 / IL4 / ID3 / ID4 | 0.938 / 0.974 / 0.870 / 0.916 | 0.970 / 0.979 / 0.919 / 0.912 | 0.979 / 0.982 / 0.941 / 0.922 | 0.983 / 0.983 / 0.949 / 0.937 |

- **The rankers behave the same on both samples**: IL1 top-1 0.946 and 0.947 (50 trees × depth 4), 0.934 and 0.935 (20 trees × depth 3); the
  per-|η| differences are within what 300-650 crossings per interval allow. The full tables per surface and |η|:
  `eval/rank_rates_mixed_test.md`, `eval/rank_rates_mixed_test_htt.md`, and the `rates` blocks of
  `eval/partb_results_rkmx_*` on WDMac.

### The ejection curve on the mixed validation set, and the two picks [M]

Inner top, second or skip on the fixed ladder-bit tables. 50 trees × depth 4 ranker; core widths in µm; the last column is the change of
prompt z0 and of b/c-daughter d0 against price 100 with the paired error, on the combined validation set.

| price | TTbar 8: b/c d0 / prompt z0 / displaced d0 | wrong IL1 offers left out / own dropped | H→ττ 4: b/c d0 / prompt z0 / displaced d0 | wrong left out / own dropped | combined: b/c d0 / prompt z0 / displaced d0 | sum (rule 1) | against 100: prompt z0; b/c d0 (rule 2) |
|---|---|---|---|---|---|---|---|
| 9.21 | 24.0 / 115.7 / 369 | 64.5 % / 12.6 % | 31.2 / 120.5 / 682 | 60.8 % / 13.4 % | 25.0 / 116.9 / 422 | 3.648 | +23.3 ± 1.3; +1.9 ± 1.2 |
| 12 | 23.2 / 107.3 / 371 | 61.9 % / 9.4 % | 27.8 / 112.7 / 682 | 56.6 % / 9.6 % | 23.5 / 108.8 / 421 | 3.489 | +15.2 ± 1.0; +0.4 ± 0.9 |
| **16 (rule 1)** | 22.7 / 101.2 / 391 | 57.8 % / 6.7 % | 25.4 / 107.3 / 674 | 51.2 % / 6.8 % | 22.9 / 103.2 / 439 | **3.450** | +9.6 ± 0.8; −0.1 ± 0.8 |
| 20 | 23.2 / 98.3 / 402 | 57.0 % / 5.1 % | 25.4 / 103.9 / 690 | 47.0 % / 5.1 % | 23.5 / 99.8 / 451 | 3.472 | +6.2 ± 0.6; +0.4 ± 0.6 |
| 30 | 23.0 / 95.6 / 419 | 50.8 % / 3.3 % | 30.2 / 100.0 / 697 | 44.0 % / 3.3 % | 23.3 / 96.6 / 459 | 3.456 | +3.0 ± 0.4; +0.3 ± 0.6 |
| 50 | 22.4 / 93.7 / 425 | 41.7 % / 1.8 % | 30.2 / 98.0 / 722 | 37.3 % / 1.7 % | 22.9 / 94.7 / 481 | 3.473 | +1.2 ± 0.3; −0.2 ± 0.4 |
| 75 | 22.2 / 92.8 / 441 | 35.8 % / 1.3 % | 30.2 / 96.7 / 761 | 33.1 % / 1.2 % | 22.9 / 94.0 / 504 | 3.530 | +0.4 ± 0.2; −0.2 ± 0.2 |
| **100 (rule 2)** | 22.5 / 92.3 / 486 | 32.6 % / 0.9 % | 30.2 / 96.1 / 761 | 30.1 % / 0.9 % | 23.1 / 93.6 / 527 | 3.599 | — |
| 150 | 22.2 / 91.9 / 486 | 28.2 % / 0.7 % | 30.2 / 96.1 / 780 | 25.3 % / 0.6 % | 22.9 / 93.1 / 536 | 3.611 | |
| 200 | 22.4 / 91.6 / 496 | 26.2 % / 0.6 % | 30.2 / 96.1 / 790 | 21.7 % / 0.5 % | 22.7 / 92.9 / 545 | 3.625 | |

(The H→ττ b/c-daughter column rests on a handful of tracks and moves in jumps. The 20 trees × depth 3 curve has the same shape:
`logs/fu4_rkmx_out_d3_n20c.log`.)

- **Rule 1 (smallest sum of the three normalised widths among 12-75): 16, for both rankers.** As before, the sum
  is shallow: 3.45-3.53 across 12-75 for the 50 trees × depth 4 ranker.
- **Rule 2 (the lowest price that keeps prompt z0 and b/c-daughter d0 within one paired error of their values at
  100): no price below 100 qualifies, for either ranker.** b/c-daughter d0 would allow anything down to 12, but
  prompt z0 is already 0.4 ± 0.2 µm wider at 75 and 1.2 ± 0.3 µm wider at 50. The pick is 100.
- **Said plainly: the data do not support moving away from 100 if the prompt core is to be protected.** Every step
  down buys displaced tracks (527 → 439 µm from 100 to 16 on the combined validation set) by dropping own clusters
  (0.9 % → 6.7 %), and prompt z0 pays at once. The two samples agree on this: the curves have the same shape, and
  the dropped-own-cluster rates are equal within 0.1-0.8 points at every price.
- An "in-between" value is therefore a statement of how many µm of prompt z0 a given gain for displaced tracks is
  worth, not something the data locate. For reference, on the combined validation set: 75 costs 0.4 µm in prompt z0
  for 23 µm in displaced d0; 50 costs 1.2 µm for 46 µm; 30 costs 3.0 µm for 68 µm; 16 costs 9.6 µm for 88 µm.

### Test samples, quoted once [M]

Core width ± error with the 95 % width in brackets, µm. b/c-daughter d0 for TTbar and combined; **prompt d0** in
its place for H→ττ (25 b/c daughters only).

| ranker | fit and choice | TTbar 9, 10: b/c d0 | prompt z0 | displaced d0 | H→ττ 5: prompt d0 | prompt z0 | displaced d0 | combined: b/c d0 | prompt z0 | displaced d0 |
|---|---|---|---|---|---|---|---|---|---|---|
| — | seedlessRefit as stored | 19.8 ± 0.7 (673) | 89.4 ± 1.1 (1502) | 365 ± 49 | 37.3 | 92.0 ± 2.4 (1477) | 741 ± 132 | 19.8 ± 0.8 (656) | 89.8 ± 1.1 (1492) | 418 ± 54 |
| — | TRUTH-ONLY ceiling, ladder-bit tables | 20.1 ± 0.8 (131) | 85.7 ± 0.9 (560) | 214 ± 20 | — | 89.7 ± 2.4 (582) | 318 ± 58 | 20.0 ± 0.7 (130) | 86.2 ± 1.0 (567) | 233 ± 18 |
| 50 trees × depth 4 | regression-fitted, top choice | 26.4 ± 1.5 (631) | 103.0 ± 1.4 (2339) | 688 ± 50 | — | 107.5 ± 2.9 (2197) | 1014 ± 147 | 26.2 ± 1.4 (602) | 103.8 ± 1.3 (2315) | 740 ± 50 |
| 50 trees × depth 4 | ladder-bit tables, top choice | 22.6 ± 1.4 (670) | 92.2 ± 1.0 (1295) | 744 ± 76 | 38.9 | 96.1 ± 2.6 (1319) | 1494 ± 253 | 22.4 ± 1.3 (661) | 92.9 ± 1.2 (1294) | 837 ± 76 |
| 50 trees × depth 4 | ladder-bit tables, inner top or second | 22.2 ± 1.3 (683) | 90.4 ± 1.0 (948) | 707 ± 70 | — | 93.6 ± 2.6 (991) | 1323 ± 269 | 21.9 ± 1.2 (661) | 91.1 ± 1.2 (945) | 791 ± 68 |
| 50 trees × depth 4 | **inner top, second or skip, price 100 (rule 2 pick; †)** | **21.5 ± 1.1 (656)** | **91.0 ± 1.0 (1050)** | **466 ± 48** | 38.1 ± 0.6 | **94.3 ± 2.6 (1043)** | **948 ± 239** | **21.3 ± 1.1 (612)** | **91.5 ± 1.2 (1047)** | **533 ± 51** |
| 50 trees × depth 4 | inner top, second or skip, model's 9.21 | 25.5 ± 1.5 (737) | 112.8 ± 1.6 (1847) | 449 ± 51 | — | 119.2 ± 4.4 (1836) | 752 ± 203 | 25.3 ± 1.5 (721) | 113.9 ± 1.8 (1843) | 488 ± 52 |
| 50 trees × depth 4 | inner top, second or skip, price 16 (rule 1 pick) | 22.8 ± 1.2 (708) | 99.8 ± 1.4 (1723) | 459 ± 51 | — | 102.4 ± 3.1 (1654) | 767 ± 219 | 22.7 ± 1.2 (684) | 100.3 ± 1.5 (1714) | 506 ± 54 |
| 20 trees × depth 3 | regression-fitted, top choice | 29.5 ± 2.1 (861) | 108.7 ± 1.7 (3459) | 753 ± 57 | — | 112.9 ± 3.5 (3175) | 1093 ± 191 | 29.2 ± 2.0 (838) | 109.6 ± 1.5 (3384) | 798 ± 57 |
| 20 trees × depth 3 | ladder-bit tables, top choice | 25.9 ± 1.6 (1014) | 98.3 ± 1.2 (3278) | 943 ± 75 | 40.4 | 101.5 ± 3.2 (2875) | 1686 ± 245 | 25.7 ± 1.6 (987) | 98.8 ± 1.3 (3187) | 1031 ± 77 |
| 20 trees × depth 3 | ladder-bit tables, inner top or second | 24.0 ± 1.4 (1010) | 94.5 ± 1.1 (2076) | 880 ± 82 | — | 95.7 ± 2.3 (1839) | 1398 ± 232 | 23.9 ± 1.3 (970) | 94.7 ± 1.1 (2043) | 945 ± 78 |
| 20 trees × depth 3 | **inner top, second or skip, price 100 (rule 2 pick; †)** | 22.7 ± 1.2 (736) | 94.3 ± 1.2 (1912) | 561 ± 63 | 39.3 ± 0.6 | 96.6 ± 2.5 (1754) | 1005 ± 244 | 22.4 ± 1.2 (712) | 94.6 ± 1.2 (1876) | 631 ± 57 |
| 20 trees × depth 3 | inner top, second or skip, model's 9.21 | 25.5 ± 1.6 (750) | 120.1 ± 2.3 (2732) | 473 ± 61 | — | 127.8 ± 4.4 (2565) | 744 ± 183 | 25.3 ± 1.7 (731) | 121.4 ± 2.3 (2729) | 518 ± 60 |
| 20 trees × depth 3 | inner top, second or skip, price 16 (rule 1 pick) | 23.9 ± 1.3 (728) | 105.1 ± 1.7 (2600) | 484 ± 63 | — | 107.7 ± 3.7 (2448) | 773 ± 208 | 23.8 ± 1.3 (711) | 105.7 ± 1.7 (2612) | 542 ± 62 |

Leave-out behaviour on the test samples, 50 trees × depth 4 (20 trees × depth 3 in brackets): wrong IL1 offers left out at price 100:
TTbar 34.4 % (47.3 %), H→ττ 33.1 % (45.1 %); own IL1 top choices dropped: TTbar 1.0 % (1.3 %), H→ττ 1.2 % (1.5 %).
At 16: left out 56.2 % (67.5 %) and 52.5 % (63.2 %); dropped 6.8 % (7.3 %) and 7.1 % (7.7 %).

- **Prompt z0 holds on H→ττ.** The adopted line (50 trees × depth 4, price 100) is 94.3 ± 2.6 µm against seedlessRefit's
  92.0 ± 2.4 µm (ratio 1.03; TTbar 91.0 against 89.4, ratio 1.02), with a narrower 95 % width on both samples
  (1,043 against 1,477 µm; 1,050 against 1,502 µm). Prompt d0: 38.1 against 37.3 µm (TTbar 37.7 against 36.3).
- **Displaced tracks are worse on H→ττ for everything**, and the gap to seedlessRefit is not resolved there:
  948 ± 239 against 741 ± 132 µm at price 100 (720 tracks, 50 events). On TTbar it is 466 ± 48 against 365 ± 49.
  Combined: 533 ± 51 against 418 ± 54 µm, a factor 1.28.
- **The top choice without ejection is poor for displaced tracks on H→ττ** (1,494 ± 253 µm, twice seedlessRefit):
  the ejection matters more there than on TTbar.
- **Rule 1's pick (16) repeats the earlier picture on both samples:** displaced d0 a little better (459 against 466
  on TTbar, 767 against 948 ± 239 on H→ττ), prompt z0 8-9 µm worse on both.

### Does mixing change the TTbar numbers? [M]

Same TTbar test tracks; "previous chain" = forests trained on TTbar only, coefficient tables from TTbar and H→ττ 1-5
(the hardware-form line above). Change with the paired error, µm:

| ranker | variant | previous chain: b/c d0 / prompt z0 / displaced d0 | mixed training | change: b/c d0 | prompt z0 | displaced d0 |
|---|---|---|---|---|---|---|
| 20 trees × depth 3 | top choice | 25.1 / 98.8 / 967 | 25.9 / 98.3 / 943 | +0.8 (± 0.7) | −0.4 (± 0.4) | −24 (± 45) |
| 20 trees × depth 3 | inner top, second or skip, price 100 | 22.9 / 94.2 / 548 | 22.7 / 94.3 / 561 | −0.3 (± 0.5) | +0.1 (± 0.3) | +13 (± 27) |
| 50 trees × depth 4 | top choice | 22.8 / 92.6 / 742 | 22.6 / 92.2 / 744 | −0.3 (± 0.4) | −0.4 (± 0.4) | +2 (± 37) |
| 50 trees × depth 4 | inner top, second or skip, price 100 | 21.4 / 91.0 / 473 | 21.5 / 91.0 / 466 | +0.1 (± 0.4) | 0.0 (± 0.3) | −7 (± 22) |

- **No. Mixing changes no TTbar number by more than about one paired error** (declared test: twice). IL1 top-1 on
  TTbar: 0.946 with mixed forests, 0.947 with TTbar-only ones.
- The reverse question (does a TTbar-only chain do worse on H→ττ than the mixed one?) was not measured: the
  TTbar-only chain's coefficient tables had used H→ττ 5, so it has no clean H→ττ test.

### What this run adds and what it does not

- The adopted form carries over to a second population for the prompt core and for the rankers' rates, with
  forests and tables that never saw the H→ττ test file.
- It does not settle displaced tracks on H→ττ (errors of 130-250 µm on 720 tracks), nor b/c daughters there (25
  tracks).
- **H→ττ 7 and 8 remain untouched** and are the only clean files left; TTbar 9 and 10 and now H→ττ 5 have been
  looked at.

## Outer slot counts for the 99 % window, with and without the disc pair ranker (2026-11-25, 17:20-17:58 CST)

The physicist (2026-11-25):
- "Adopt 99%, but while I thought of nice even numbers before for symmetry, because we're using BDTs the power-of-2
  slots aren't a huge boon, right? So maybe we can resize them appropriately to the region and layers?"
- On the disc pair ranker: "This looks good... is this proposal a replacement for the individual scorers? Do we save
  significantly on resources (% VP1802 please, for 1 unit) if so?"
- "Agreed to re-validate things after fixes are in to ensure latency and gains still hold up."

Everything here is on today's geometry, before the fix package (`FIX_PACKAGE.md`). The build agent puts the counts into
the fixed chain and re-validates.

### Declaration (written 17:20 CST, before any number of this study)

**Setup:**
- the 99 % OT-only outer window (adopted), built as in the previous section;
- matched tracks;
- choices on validation (TTbar 8, H→ττ 4), test (TTbar 9, 10, H→ττ 5) for reporting;
- truth only for labels and evaluation.

**Slot rule, per surface (validation):**
- the smallest integer k such that the track's own cluster lies in the window but beyond the nearest k slots on at
  most 0.1 % of the surface's crossings;
- the curve for k = 1-24 is reported per surface (validation and test), so the trade against instances is visible;
- each slot is one forest instance.

**Layout with single scorers on all four outer surfaces:**
- the counts from the rule, with the 99 % forests (`wide0.99`, trained on the nearest 16 / 4 / 16 / 8) and threshold
  0.1;
- a surface is retrained only where its count exceeds the slot count its forest was trained on. It is then trained on
  the nearest k, with everything else as before;
- the others keep their forests: applying a forest to fewer slots than it was trained on leaves its training rows valid.

**Layout with single scorers on IL3 / IL4 and the disc pair ranker on ID3 + ID4:**
- the barrel counts as in the first layout;
- the pair ranker as declared in the previous section (shared form, 50 trees × depth 3, the same inputs and label),
  retrained at 99 % for every nearest k3 × nearest k4 in the grid
  - (4, 4), (6, 4), (6, 6), (8, 4), (8, 6), (8, 8), plus the per-surface rule's (k_ID3, k_ID4) if not in the grid;
  - candidates (k3 + 1) × (k4 + 1) − 1, plus the singles of tracks that cross only one disc;
- the threshold per grid point chosen on validation from {0.1, 0.2, 0.3, 0.4, 0.5};
- **the choice of (k3, k4):** the smallest candidate count whose right-pair rate (all disc-pair tracks, validation) is
  within one binomial error of the grid's best.

**Reference line, the pair ranker everywhere:** barrel and disc pairs, shared forest at 99 %, nearest 4 × nearest 4,
threshold on validation.

**Declared extra line, one pooled single-scorer forest:**
- one forest (50 trees × depth 3) scores all four outer surfaces, with the surface as an input;
- trained on the 99 % candidates of all four surfaces at the first layout's counts, as one sample;
- applied with those counts and threshold 0.1;
- 100 trees × depth 3 (the same depth) is trained only if the 50-tree form is below the per-surface forests on
  validation;
- **its instance count:** the largest per-track need, Σ over the outer surfaces a track crosses of their slot counts,
  over every crossing pattern that occurs. The crossing patterns and their shares are reported.

**Ranking quality per layout** (validation for choices, test reported):
- the right outer choice per pair type and over all tracks. A member is right when an own cluster is chosen, or nothing
  is chosen on a surface where the track has no own cluster, or the surface is not crossed;
- the own cluster kept per surface;
- the same at |η| 1.6-2.0 and above 2.4;
- paired differences against today with event-bootstrap errors (200 draws).

**Chain (if cheap), labelled pre-fix:**
- the first and second layouts through today's chain in the 27-fit final-fit-only form, against today's 27-fit form
  and against the 99 % window at 8 / 4 / 16 / 8;
- the five decision columns, 200 event-bootstrap draws.

**Costs [E]:**
- **forest instances per pipeline** and their LUTs at 12 LUTs per trained node (about 4k per instance at the 99 %
  forests' 320-342 nodes), per unit (2 pipelines) and as % of the VP1802 (3,360,896 LUTs) and the VU13P (1,728,000);
- **pair-input logic:** two multiplications per pair candidate (DSPs);
- **choice levels** (⌈log2 k⌉ per surface, ⌈log2 candidates⌉ for the pair) and clocks at about one level per clock,
  against today's 8 / 4 / 8 / 4;
- **lines:** today; 99 % at 8 / 4 / 16 / 8; the first layout; the second layout; the pair ranker everywhere; the pooled
  line;
- **the VP1802 board check** (3 units on 4 pipelines; today's 48-61 % of LUTs, the 70 % guide): with the outer slot
  change and the adopted fit layout's LUTs from `SKIPS_IN_THE_FIT.md`.

**Material / minor:**
- Material (a ruling first): a test number in a choice; changing the rule, the grids or the choice of (k3, k4) after
  a number is seen.
- Minor: job splitting, report lines, cost-estimate details.

**Outputs:** `scratch_local/direct_regression_bdt/outer_windows_pair/slots_*`; code `owpr.py` (`slots*` commands);
tables in `tables_outer_slots.md`. Nothing is deleted, replaced intermediates included.

### Answer first [M ranking level; E costs]

1. **Slot counts at 99 %, by the declared rule** (validation; the own cluster beyond the slots on at most 0.1 % of
   crossings): **IL3 5, IL4 3, ID3 16, ID4 9**.
   - That is 33 forest instances per pipeline, 3 fewer than the adopted 8 / 4 / 16 / 8 and 9 more than today's
     8 / 4 / 8 / 4.
   - Only ID4's forest is retrained: 9 slots against the 8 it was trained on. IL3, IL4 and ID3 keep the 99 % forests.
   - **Ranking quality** (test, right outer choice over all tracks) equals the 8 / 4 / 16 / 8 layout within errors:
     93.49 against 93.54 %, both +0.3-0.4 points against today.
   - **The deepest choice stays at 4 comparator levels:** ID3's 16 sets it. ID4's 9 slots also need 4 levels, but run
     beside ID3.
2. **The disc pair ranker on ID3 + ID4** (with IL3 5 and IL4 3 as single scorers):
   - **The declared grid rule picks nearest 6 × nearest 4:** 34 candidates, threshold 0.3.
   - **It is a full replacement of the ID3 and ID4 single scorers.** It also covers tracks that cross one disc only,
     and the "nothing good" case.
   - **It saves nothing at 99 %:**
     - at 6 × 4, 34 instances replace the singles' 25: +72k LUTs per unit, **+2.1 % of a VP1802 per unit**, plus 136
       DSPs per unit and 2 more choice levels;
     - at 4 × 4 (24 candidates; 0.22 points below the best on validation, just outside the rule's one error), 24
       replace 25: **−0.2 % of a VP1802 per unit**, plus 96 DSPs and 1 more level.
   - **What it buys is quality** (test):
     - right outer choice on the disc pair 93.6 % against 88.9 % for the single scorers at the rule's counts (today
       89.1 %);
     - +9.8 points at |η| above 2.4;
     - ID4 keeps its own cluster on 89.8 against 87.2 % of crossings.
3. **Pooling across surfaces is not worth it.**
   - **No track crosses more than two outer surfaces, and none crosses an outer barrel and an outer disc surface.** The
     patterns are IL3, IL3 + IL4, ID3, ID3 + ID4.
   - A pool therefore needs max(5 + 3, 16 + 9) = 25 instances against 33: 8 fewer, about 1.9 % of a VP1802 per unit.
   - **The pooled forest ranks worse:** one forest with the surface as an input loses 0.4 points over all tracks and
     0.4 on the discs (test) against the per-surface forests. 100 trees are worse still.
   - It also needs a router from the four surfaces' slots into the pool.
4. **The VP1802 board** (3 units on 4 pipelines, LUTs; today 48-61 %, 70 % guide):

   | layout | LUTs |
   |---|---|
   | 99 % at 8 / 4 / 16 / 8, plus the adopted fit layout | **55-68 %** |
   | the rule's counts | 53.5-66.5 % |
   | with the disc pair ranker at 6 × 4 | 58-71 % (over the guide at the upper estimate) |
   | with the disc pair ranker at 4 × 4 | 53-66 % |

   Your 56-69 % for the first line is confirmed to within a point.

### Slot curves at 99 % [M]

Own cluster in the window but beyond the nearest k slots, % of crossings. The rule's count is bold; full curves up to
k = 24 are in `tables_outer_slots.md`.

| surface (validation) | k = 1 | 2 | 3 | 4 | 5 | 6 | 8 | 9 | 12 | 14 | 16 | 20 | outside the window |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| IL3 | 4.24 | 0.73 | 0.27 | 0.14 | **0.09** | 0.06 | 0.03 | 0.03 | 0.01 | 0.01 | 0.01 | 0.01 | 0.56 |
| IL4 | 1.62 | 0.20 | **0.02** | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.51 |
| ID3 | 10.78 | 4.55 | 2.27 | 1.31 | 0.96 | 0.73 | 0.47 | 0.35 | 0.19 | 0.10 | **0.09** | 0.03 | 0.62 |
| ID4 | 7.38 | 2.56 | 1.18 | 0.70 | 0.42 | 0.28 | 0.15 | **0.08** | 0.00 | 0.00 | 0.00 | 0.00 | 0.62 |

- **Test at the rule's counts:** 0.09 / 0.04 / 0.13 / 0.05 %.
- **The knee for ID3 is softer than for the others.** 12 slots leave 0.19 % (validation) and 0.22 % (test); each slot
  below 16 costs about 0.02-0.05 points of crossings.
- **Clusters in the 99 % window** (99 % point / largest): IL3 22 / 202, IL4 9 / 23, ID3 34 / 103, ID4 22 / 34
  (validation).

### Ranking quality per layout [M]

Test; %; in brackets, the change against today ± event-bootstrap paired error (200 draws). Validation is in the
tables file and agrees.

| layout | right, barrel pair | right, disc pair | right, all tracks | right, \|η\| 1.6-2.0 | right, \|η\| above 2.4 | own kept IL3 / IL4 / ID3 / ID4 |
|---|---|---|---|---|---|---|
| today (98 %, 8 / 4 / 8 / 4) | 95.37 | 89.06 | 93.16 | 92.83 | 82.69 | 90.94 / 91.96 / 89.20 / 87.25 |
| 99 % at 8 / 4 / 16 / 8 | 95.99 (+0.62 ± 0.10) | 89.00 (−0.06 ± 0.14) | 93.54 (+0.38 ± 0.08) | 92.81 (−0.02 ± 0.20) | 83.46 (+0.78 ± 0.85) | 91.59 / 92.64 / 89.25 / 87.02 |
| **single scorers at the rule's counts (5 / 3 / 16 / 9)** | 95.98 (+0.61 ± 0.10) | 88.87 (−0.20 ± 0.14) | 93.49 (+0.33 ± 0.08) | 92.69 (−0.14 ± 0.20) | 83.72 (+1.03 ± 0.76) | 91.58 / 92.62 / 89.25 / 87.19 |
| **single scorers on IL3 / IL4, disc pair ranker 6 × 4** | 95.98 (+0.61 ± 0.10) | 93.58 (+4.52 ± 0.21) | 95.14 (+1.98 ± 0.09) | 93.13 (+0.30 ± 0.30) | 92.51 (+9.82 ± 1.93) | 91.58 / 92.62 / 89.69 / 89.80 |
| pair ranker everywhere, 4 × 4 (reference) | 91.11 (−4.26 ± 0.17) | 92.33 (+3.27 ± 0.22) | 91.54 (−1.62 ± 0.12) | 92.24 (−0.59 ± 0.31) | 93.02 (+10.34 ± 1.94) | 87.81 / 89.67 / 88.59 / 88.34 |
| pooled forest, 50 trees (declared extra line) | 95.58 (+0.21 ± 0.10) | 88.43 (−0.64 ± 0.18) | 93.08 (−0.09 ± 0.08) | 92.53 (−0.30 ± 0.24) | 82.95 (+0.26 ± 0.95) | 91.43 / 92.40 / 89.10 / 86.81 |
| pooled forest, 100 trees | 95.14 (−0.23 ± 0.12) | 88.08 (−0.98 ± 0.17) | 92.67 (−0.49 ± 0.09) | 92.51 (−0.32 ± 0.23) | 82.69 (+0.00 ± 0.91) | 91.08 / 92.29 / 89.06 / 86.45 |

- **Member right per surface** (test; an own cluster chosen, or nothing where there is no own cluster), IL3 / IL4 /
  ID3 / ID4:
  - today 96.1 / 97.4 / 92.2 / 89.8;
  - the rule's counts 96.9 / 97.8 / 92.1 / 89.6;
  - with the disc pair ranker 96.9 / 97.8 / 94.1 / 95.0.
- **The disc pair ranker 4 × 4** (the alternative) is in the tables file.

**The disc pair grid** (validation, right pair on the disc-pair tracks; threshold per point from 0.1-0.5):

| nearest k3 × k4 | 4 × 4 | 6 × 4 | 6 × 6 | 8 × 4 | 8 × 6 | 8 × 8 | 16 × 9 (the rule's) |
|---|---|---|---|---|---|---|---|
| candidates | 24 | **34** | 48 | 44 | 62 | 80 | 169 |
| threshold | 0.2 | 0.3 | 0.2 | 0.3 | 0.2 | 0.2 | 0.3 |
| right pair, % (± 0.26-0.27) | 93.26 | **93.48** | 93.45 | 93.53 | 93.38 | 93.47 | 93.22 |

- **More candidates do not help:** the curve is flat from 6 × 4 on, and the rule's 16 × 9 is lower.
- **The rule:** the smallest candidate count within one error of the best (8 × 4, 93.53 ± 0.26). That is 6 × 4; 4 × 4 is
  0.27 below the best, just outside.

### Cost per layout [E]

Basis: 4k LUTs per forest instance (12 LUTs per trained node at 320-346 nodes); two multiplications per pair
candidate; about one clock per comparator level.

| line | slots / candidates | instances per pipeline | LUTs per unit | % VP1802 per unit | % VU13P per unit | pair-input DSPs per unit | deepest choice (levels; today 3) | VP1802 board: LUT points against today |
|---|---|---|---|---|---|---|---|---|
| today | 8 / 4 / 8 / 4 | 24 | 192k | 5.7 % | 11.1 % | 0 | 3 | 0 |
| 99 % at 8 / 4 / 16 / 8 | 8 / 4 / 16 / 8 | 36 | 288k | 8.6 % | 16.7 % | 0 | 4 (+1) | +5.7 |
| **single scorers at the rule's counts** | **5 / 3 / 16 / 9** | **33** | **264k** | **7.9 %** | **15.3 %** | 0 | 4 (+1) | +4.3 |
| **singles on IL3 / IL4, disc pair ranker 6 × 4** | 5 / 3, 34 pairs | 42 | 336k | 10.0 % | 19.4 % | 136 | 6 (+3), plus 1-2 for the pair inputs | +8.6 |
| singles on IL3 / IL4, disc pair ranker 4 × 4 | 5 / 3, 24 pairs | 32 | 256k | 7.6 % | 14.8 % | 96 | 5 (+2), plus 1-2 | +3.8 |
| pair ranker everywhere, 4 × 4 (reference) | 24 pairs | 24 | 192k | 5.7 % | 11.1 % | 96 | 5 (+2), plus 1-2 | 0 |
| pooled single-scorer forest | a pool of 25 | 25 | 200k | 6.0 % | 11.6 % | 0 | 4 (+1), plus a router | +0.5 |

- **The disc part alone,** per unit:
  - the single scorers at 16 / 9 are 25 instances, 200k LUTs, 6.0 % of a VP1802;
  - the pair ranker at 6 × 4 is 272k (8.1 %), and at 4 × 4 192k (5.7 %, plus 96 DSPs, 0.7 % of its DSPs).
- **The board check:** today's 48-61 % plus the points above, plus the adopted fit layout's +40k LUTs (30k against 10k
  per pair of pipelines in `SKIPS_IN_THE_FIT.md`, two pairs): 1.2 points.
- **Not counted:** the keep-nearest stage for the larger windows. The build agent's desk item in `FIX_PACKAGE.md` covers
  it.

### The chain (pre-fix): not completed

- The declared "if cheap" chain lines were queued on the shared lane. The single-scorer layout's 27-fit inputs ran
  (17:30-17:35 CST; `wchain_slots_a_{val,test}.npz`).
- Its evaluation and the disc-pair layout's chain could not get the lane: the build agent's fixed-chain lines held it
  from 17:35 to 17:56 CST.
- I stopped my remaining queued jobs rather than block it. The fixed chain re-validates the counts anyway.

### What ALGORITHM.md would need (for the coordinator)

- **The outer slot counts on the 99 % window:**
  - IL3 5, IL4 3, ID3 16, ID4 9, if the rule's counts are adopted;
  - or the adopted 8 / 4 / 16 / 8.
  - The slots fill nearest first, as today.
- **The ID4 forest** at 9 slots is retrained (`outer_windows_pair/slots_single_ID4_k9.ubj`). IL3, IL4 and ID3 keep
  `outer_windows_pair/wide0.99_{IL3,IL4,ID3}.ubj`. The threshold stays 0.1.
- **If the disc pair ranker is adopted:**
  - candidates (nearest k3 or none on ID3) × (nearest k4 or none on ID4), without the empty pair. A track that crosses
    one disc only gets that disc's nearest k with the other member "not crossed";
  - k3 × k4 = 6 × 4 (34 candidates, threshold 0.3) or 4 × 4 (24, threshold 0.2);
  - the best-scored candidate is kept if its score is at least the threshold, otherwise neither disc gets a cluster;
  - inputs: both members' four differences, slot index, present / none / not-crossed flag and window count; the 22 OT
    inputs; Δu, Δv, the chord's slope against the OT in r-φ and r-z, and each member's angles against the chord; the
    pair type and the region (the forest does not use the last two);
  - forest: 50 trees × depth 3 (`outer_windows_pair/slots_pair_disc_{6x4,4x4}.ubj`).

### For the build agent (to put into the fixed chain)

| item | single-scorer layout (rule) | with the disc pair ranker |
|---|---|---|
| IL3 slots, forest, threshold | 5, `wide0.99_IL3.ubj`, 0.1 | the same |
| IL4 | 3, `wide0.99_IL4.ubj`, 0.1 | the same |
| ID3 | 16, `wide0.99_ID3.ubj`, 0.1 | the pair ranker |
| ID4 | 9, `slots_single_ID4_k9.ubj`, 0.1 | the pair ranker |
| disc pair | — | nearest 6 × 4, `slots_pair_disc_6x4.ubj`, threshold 0.3 (or 4 × 4, `slots_pair_disc_4x4.ubj`, 0.2) |
| selections on the current geometry | `outer_windows_pair/sel_slots_a_*` | `outer_windows_pair/sel_slots_b_*` (validation and test only) |

- All files are under `scratch_local/direct_regression_bdt/outer_windows_pair/`.
- The counts are sized on today's crossing rule. With the fixed rules (the disc band 16-16.5 cm, the barrel ends) the
  curves should be re-read before freezing them.

### Choices for the physicist (each with the alternative)

1. **Slot counts:**
   - the rule's IL3 5, IL4 3, ID3 16, ID4 9: 33 instances, the same ranking, −0.7 % of a VP1802 per unit against
     8 / 4 / 16 / 8;
   - or keep the adopted 8 / 4 / 16 / 8: 36 instances, no retraining;
   - or cut ID3 to 12: −4 instances (−0.95 % per unit), 0.19-0.22 % of crossings lose their own cluster to the slots
     instead of 0.09-0.13 %.
2. **The disc pair ranker:**
   - adopt it for quality: +4.5 points right on the disc pair, +9.8 at |η| above 2.4. At 4 × 4 the cost is
     resource-neutral (−0.2 % of a VP1802 per unit), +1 choice level and 1-2 clocks of pair inputs. At 6 × 4 (the rule's
     pick) it is +2.1 % per unit and +3 levels, and the VP1802 board's upper LUT estimate passes the 70 % guide;
   - or keep the single scorers on the discs.
   - It does not save resources in either form.
3. **Pooling:** not recommended. It would save 8 instances, but ranks 0.4 points worse and needs a router.
4. **The pair ranker on the barrel:** not supported. It is 4.3 points worse on the barrel pair.

### Deviations from the declaration

- **Minor, documented:**
  - **the grid job:** it was stopped by the guard at 1.415 GB after five points. It was rerun one point per process; the
    five forests already written were loaded, not retrained or overwritten;
  - **the code** is `owslots.py` (with `owpr_slots_chain.py` for the chain), not `owpr.py` as the declaration said;
  - **the chain lines** were not completed (above);
  - **the disc pair ranker 4 × 4** is reported from its validation grid point and its cost; its test ranking line and
    chain were not run.
- **Material: none.** No test number entered a choice; the rule, the grid and the (k3, k4) choice are as declared.
- **Nothing was deleted.**

### Resources [M]

- 17 guarded jobs on the shared lane, up to 1.34 GB, 3 threads (the guard stopped one, above).
- About 60 MB of new outputs on the internal disk (21 GB free).

### Files

- **Tables:** `doc-archive/br-gbl/tables_outer_slots.md`.
- **Code (`scratch_local/direct_regression_bdt/`):** `owslots.py`, `owpr_slots_chain.py`, `run_owslots.sh`,
  `run_owslots2.sh` (not run).
- **Outputs (`outer_windows_pair/`):**
  - `slots_curve.json`, `slots_singles.json`;
  - `slots_pair_*.json` / `.ubj`, `slots_pairs.json`;
  - `slots_pooled*`, `slots_quality.json`, `slots_cost.json`;
  - `sel_slots_*`;
  - `wchain_slots_a_*`.
- **The frozen declaration:** `/Volumes/WDMac/smartpixels_scratch/direct_regression_bdt/logs/OUTER_SLOTS_declaration_2026-11-25_1720.md`.

## Wider outer windows, a pair ranker beside today's outer scorers, and the region question (2026-11-25, 15:05-15:55 CST; the chain part of the pair ranker not yet done)

- **The physicist:**
  - "Yes, widen the outer windows, and yes, pair ranker should run in parallel. I hope that ranker can in fact replace
    the individual scorers, so test also the IL3 / IL4 region symmetrically. Also, are the rankers dependent on which
    region they're in (barrel, endcap, overlap)?"
  - Earlier: "We need to take extreme care in adding additional latency, we are near the threshold".
- **Plan:** `OUTER_WINDOWS_AND_PAIR_RANKER_PLAN.md`, written 15:05 CST before any number; frozen copy
  `logs/OUTER_WINDOWS_AND_PAIR_RANKER_PLAN_as_declared_2026-11-25_1505.md`.
- **Tables:** `tables_outer_windows_pair_ranker.md`.
- **Data use:** every choice on validation (TTbar 8, H→ττ 4); test (TTbar 9, 10, H→ττ 5) for reporting. Truth only for
  labels, window sizing (today's own-cluster pairs of TTbar 1, 2, 3, 5) and evaluation.
- **Chain numbers** use my explicit 27-fit final-fit-only form (outer "top or skip, never both" × inner "top, second or
  skip", price 100), not the skips agent's subtraction form, whose outputs do not exist yet.
- **"A member is right"** when an own cluster is chosen, or nothing is chosen on a surface where the track has no own
  cluster at all, or the surface is not crossed. The definition is the same for every window and slot count.

### Answer first

1. **Wider windows help the chain, and 99 % is enough.**
   - **The window study:** at 99 % the own cluster falls outside the window on 0.6-0.8 % of crossings instead of
     1.5-1.8 %. At 99.5 % it is 0.2-0.3 %.
     - The windows grow fast. Mean clusters per window on IL3 / IL4 / ID3 / ID4: 1.9 / 1.2 / 5.5 / 3.7 today,
       5.1 / 2.5 / 10.6 / 6.5 at 99 %, and 23.5 / 11.6 / 21.7 / 13.6 at 99.5 %.
     - **IL4 and ID4 then lose own clusters to their 4 slots:** at 99 %, ID4 loses 0.74 % and ID3 (8 slots) 0.44 %;
       at 99.5 %, 0.17 % (IL4) and 1.11 % (ID4).
   - **The declared choice rule** (validation) took 99.5 % with all slots grown to 16 / 8 / 16 / 8.
   - **With the outer forests retrained and the chain carried through,** both 99.5 % and 99 % beat today's 27-fit form
     on prompt z0 (combined test):

     | window (outer slots) | prompt z0 core | 95 % width | prompt d0 | b/c d0 | displaced d0 |
     |---|---|---|---|---|---|
     | 99.5 % (16 / 8 / 16 / 8) | −1.1 ± 0.2 µm (90.6 → 89.4) | −64 ± 16 µm | −0.3 ± 0.1 µm | −0.4 ± 0.3 µm | +3 ± 20 µm |
     | 99 % (8 / 4 / 16 / 8) | −1.2 ± 0.3 µm | −48 ± 15 µm | −0.2 ± 0.1 µm | −0.5 ± 0.3 µm | −8 ± 19 µm |

     - Both pass the declared rule; validation agrees (−1.2 and −1.1 µm).
     - The two windows are equal within errors. 99 % is far cheaper: 12 more forest instances per pipeline instead of
       24, and 2.5-11 clusters per window on average to sort instead of 12-24.
   - **The gain needs the retrained scorers and the fit.** At the ranking level a wider window keeps the own cluster a
     little more often on the barrel (+0.6 points) and not on the discs. It also keeps more wrong clusters where the
     track has no own cluster, so the member-right rate drops by 0.3-1.0 points. The final fit then drops the wrong
     ones and keeps the recovered own ones.
2. **The pair ranker beats the single scorers on the discs and loses on the barrel.** Test, ranking level, all tracks
   of the pair type:

   | | right pair: pair ranker | right pair: today's single scorers | both own chosen: pair ranker | both own chosen: single scorers |
   |---|---|---|---|---|
   | ID3 + ID4 | 92.7 % | 89.1 % | 94.5 % | 91.8 % |
   | IL3 + IL4 | 89.8 % | 95.4 % | 98.0 % | 97.5 % |

   - **ID3 + ID4:** the gain is largest forward (|η| above 2.4: 93.5 against 82.7 % right) and for displaced tracks
     (70 against 40 %). "Both own chosen" is on tracks with an own cluster on both surfaces; its ceiling for the nearest
     4 × nearest 4 is 97.0 %.
   - **IL3 + IL4:** the pair ranker equals the single scorers when both own clusters exist. It loses on choosing
     "nothing": single-surface tracks 87.7 against 94.0 %, mostly IL3-only tracks at |η| 1.2-2.0.
   - **No variant fixes the barrel:**
     - 100 trees (same depth), separate forests per pair type, and per-pair-type thresholds;
     - today's 98 % window instead of 99.5 % brings the barrel to 93.6 %, still below 95.4 %.
   - **Over all tracks it does not replace the singles:** 90.8 % right against 93.2 %; on today's window, 93.2 % against
     93.2 %.
   - **The barrel pair is already near its ceiling:** the singles reach 97.5 % both-own against 98.2 % for the nearest
     4 × nearest 4.
   - **Latency [E]:** the same 24 forest instances (shared forest) and the same depth, but a choice over 24 candidates
     (5 comparator levels against 3) and the pair-input arithmetic. That is about 2-4 clocks more, so **not at equal
     latency**.
   - **The ranking-level best combination** (not declared, so a choice for the physicist): the pair ranker on the disc
     pair and today's single scorers on the barrel. That gives 94.4 % right over all tracks against 93.2 %; its latency
     is the pair ranker's on the disc pipeline path.
3. **Region: the scorers do not need it.**
   - A region input (barrel only / disc only / transition), added to the retrained outer forests, is never used: 0
     splits on all four surfaces, identical results. The pair forest gives it no gain either (0-0.1 %).
   - The rates do differ by region: IL3 keeps its own cluster on 93.3 % of barrel-only crossings and 75.4 % in the
     transition; the discs on 71-72 % disc-only against 88-90 % in the transition.
   - That comes from geometry: missing own clusters at the barrel ends, and the most forward tracks. tan λ and z0
     already carry the region.
   - Separate forests have little to train on: disc-only is 5-6 % of the ID3 / ID4 training rows, transition 20 % of
     IL3's; IL4 is 100 % barrel only.
4. **The fit review's crossing findings, measured here.**
   - Of IL3's 1,776 test crossings without an own cluster, 20 % have the true helix beyond the module end (|z| > 20.07
     cm) at the nominal radius, and 42 % at the nominal radius + 1 cm. At |η| 1.6-2.0 the shares are 50 % and more.
     These are geometric misses that no window recovers.
   - The disc band 16-16.5 cm (never searched) holds 4.1 % (ID3) and 6.3 % (ID4) extra crossings. On ID4 at |η|
     1.6-2.0 it is a third more (573 on top of 1,739), exactly where most tracks have only one outer surface.

### A. Wider OT-only windows [M]

- **Window refit:** today's procedure and margin at 98 / 99 / 99.5 / 99.8 %, in my own file
  (`outer_windows_pair/windows_wide.json`). The 98 % and 99 % fits reproduce today's file exactly (largest parameter
  difference 0).
- **Candidates:** rebuilt from the nano files for the widest window, with a flag per target.
  - At 98 % they differ from today's candidate tables on 0.02-0.03 % of track-surfaces. Today's φ pre-search is
    slightly narrower than the window; the 98 % row below uses the exact window.
  - Today's scorers are always evaluated on today's candidates.
- **Window study** (test; validation in the tables file; % of matched crossings):

  | target | own outside the window IL3 / IL4 / ID3 / ID4 | mean clusters in the window | overflow beyond 8 / 4 / 8 / 4 | own beyond 8 / 4 / 8 / 4 | own beyond 16 / 8 / 16 / 8 |
  |---|---|---|---|---|---|
  | 98 % | 1.57 / 1.54 / 1.79 / 1.84 | 1.9 / 1.2 / 5.5 / 3.7 | 0.8 / 0.4 / 20 / 29 | 0.00 / 0.00 / 0.14 / 0.35 | 0.00 / 0.00 / 0.03 / 0.02 |
  | 99 % | 0.61 / 0.62 / 0.76 / 0.65 | 5.1 / 2.5 / 10.6 / 6.5 | 12 / 11 / 52 / 60 | 0.03 / 0.01 / 0.44 / 0.74 | 0.00 / 0.00 / 0.13 / 0.10 |
  | 99.5 % | 0.21 / 0.24 / 0.28 / 0.18 | 23.5 / 11.6 / 21.7 / 13.6 | 88 / 88 / 80 / 91 | 0.22 / 0.17 / 0.72 / 1.11 | 0.06 / 0.04 / 0.29 / 0.32 |
  | 99.8 % | 0.17 / 0.20 / 0.21 / 0.14 | 29.2 / 14.2 / 27.8 / 17.8 | 91 / 91 / 88 / 93 | 0.25 / 0.18 / 0.78 / 1.14 | 0.08 / 0.07 / 0.34 / 0.35 |

- **The choice (validation, declared rule):**
  - slots grow where the own cluster beyond today's slots exceeds 0.2 % of crossings;
  - then the target with the most own clusters among the slots, a tie within one error going to the narrower window.

  | target | slots | own in the slots |
  |---|---|---|
  | 98 % | 8 / 4 / 8 / 8 | 92.55 ± 0.13 % |
  | 99 % | 8 / 4 / 16 / 8 | 93.54 ± 0.12 % |
  | **99.5 % (chosen)** | **16 / 8 / 16 / 8** | **93.88 ± 0.12 %** |
  | 99.8 % | 16 / 8 / 16 / 8 | 93.90 ± 0.12 % |

- **Retrained outer forests** (50 trees × depth 3, today's inputs and parameters; training rows on 16 / 8 / 16 / 8 slots
  at 99.5 %, on 16 / 4 / 16 / 8 at 99 %). Test, all matched crossings, IL3 / IL4 / ID3 / ID4:

  | scorer | own kept | member right | kept top is another particle's |
  |---|---|---|---|
  | today (98 %) | 90.9 / 92.0 / 89.2 / 87.2 | 97.2 / 98.7 / 93.2 / 90.8 | 2.6 / 1.3 / 5.8 / 8.5 |
  | 99 % (reported, not chosen) | 91.6 / 92.6 / 89.3 / 87.0 | 97.3 / 98.3 / 92.5 / 89.9 | 2.4 / 1.6 / 6.1 / 8.9 |
  | 99.5 % (chosen) | 91.5 / 92.6 / 89.1 / 87.1 | 96.9 / 98.0 / 92.2 / 89.8 | 2.5 / 1.6 / 6.2 / 9.0 |

- **The chain** (step 1 from the retrained forests; today's step-1 fit, inner candidates, step 2 and tables; 200 event
  bootstrap draws; combined test). Change against today's 27-fit form:

  | line | prompt z0 core | 95 % width | b/c d0 | prompt d0 | displaced d0 |
  |---|---|---|---|---|---|
  | 99.5 %, 27-fit form | −1.15 ± 0.24 | −64 ± 16 | −0.39 ± 0.32 | −0.27 ± 0.07 | +3 ± 20 |
  | 99 %, 27-fit form | −1.20 ± 0.25 | −48 ± 15 | −0.53 ± 0.32 | −0.22 ± 0.07 | −8 ± 19 |

  - **Rule:** both better beyond 2 errors on prompt z0, 95 % width and prompt d0, and worse on none.
  - **TTbar:** −1.1 µm prompt z0 for both. **H→ττ:** −0.9 ± 0.6 and −0.8 ± 0.6 µm.
  - **Validation:** 99.5 % −1.20 ± 0.37 µm (95 % −115 µm); 99 % −1.06 ± 0.34 µm (95 % −98 µm). On validation the 99 %
    window's displaced d0 is +49 ± 27 µm, against −8 ± 19 µm on test.
  - **Without the final-fit skip** (outer top × inner top, second or skip, against today's same pairing), the wider
    window also gains: −1.3 ± 0.3 (99.5 %) and −1.4 ± 0.3 µm (99 %) prompt z0, and −226 and −163 µm on the 95 % width.
    The displaced d0 is noisy there (+483 ± 233 µm on its 95 % width at 99.5 %).

### B. The pair ranker, ranking level [M]

- **Built as declared:**
  - pair type by the innermost crossed outer surface;
  - candidates (nearest 4 or none) × (nearest 4 or none) without the empty pair: 24 per pair type, 18.5 per track on
    average;
  - single-surface tracks: the nearest 4 with the other member "not crossed".
- **Inputs:**
  - both members' differences to the OT track;
  - slot index and present / none / not-crossed flag;
  - window counts and the 22 OT inputs;
  - pair consistency: Δu, Δv, the chord's direction against the OT in r-φ and r-z, and each member's angles against
    the chord;
  - the pair type and the region.
- **Label:** both members right, where any own cluster counts. The fit review confirms that the disc multiples are
  genuine module overlaps.
- **Training:** 0.98 M rows (half the training tracks), 343 split nodes.
- **Which inputs it uses:** the pair-consistency inputs carry most of the gain: Δv 32 %, the second member's window
  count 23 %, the slot indices 16 %, Δu 6 %, the chord in r-z 5 %.
- **Threshold:** 0.3 on validation, the edge of the declared grid. A wider diagnostic scan, declared after the first
  numbers, peaks at 0.3-0.5 and changes nothing.

| test, right pair (all tracks of the pair type) / both own chosen (tracks with an own cluster on both) | IL3 + IL4 | ID3 + ID4 | all tracks: right pair |
|---|---|---|---|
| today's single scorers (98 %) | 95.4 / 97.5 | 89.1 / 91.8 | 93.2 |
| single scorers retrained on 99.5 % | 96.0 / 98.1 | 88.8 / 91.3 | 93.5 |
| **pair ranker, 50 × depth 3, 99.5 % (declared)** | **89.8 / 98.0** | **92.7 / 94.5** | **90.8** |
| pair ranker, 100 × depth 3, 99.5 % (declared larger size) | 88.9 / 97.9 | 92.3 / 94.0 | 90.1 |
| pair ranker, one forest per pair type, 99.5 % (declared secondary) | 91.6 / 97.8 | 90.5 / 95.8 | 91.2 |
| pair ranker, 50 × depth 3, today's 98 % window (reported, not chosen) | 93.6 / 97.8 | 92.6 / 94.5 | 93.2 |
| ceiling of both own chosen, nearest 4 × nearest 4 | 99.4 at 99.5 %; 98.2 at 98 % | 97.0 at 99.5 %; 96.4 at 98 % | |

- **Single-surface tracks** (no pair possible): IL3 + IL4 type 87.7 % (pair ranker) against 94.0 % (singles); ID3 + ID4
  type 92.3 against 93.5 %.
- **By |η|** (test, pair ranker against today's singles):
  - barrel: 92.3 against 96.1 % at |η| < 0.4; 84.3 against 93.6 % at 1.2-1.6; 83.5 against 93.3 % at 1.6-2.0;
  - discs: 92.9 against 92.8 % at 1.6-2.0; 92.6 against 86.3 % at 2.0-2.4; 93.5 against 82.7 % above 2.4.
- **By class, discs:** prompt 94.8 against 93.6 %; displaced beyond 5 cm 70.2 against 40.0 %.
- **By region, discs:** disc only 83.2 against 71.0 %; transition 93.0 against 89.6 %.
- **By pT:** the pattern is the same in every pT bin (tables file).
- **Validation agrees:**
  - barrel 90.8 against 95.6 %, discs 92.9 against 88.8 %;
  - on the 98 % window, 94.1 against 95.6 % and 92.5 against 88.8 %.

**Cost and latency [E]:**
- **Forest instances:** the shared forest needs 24 per pipeline (one pair type per track), the same as today's 24, at
  the same node count (343 against today's 320-342). Separate forests need 48.
- **The choice:** argmax over 24 is 5 comparator levels against today's 3 per surface, about +1-2 clocks at 360 MHz.
- **The pair inputs:** a subtraction and a multiplication by a stored 1 / (r2 − r1) per candidate, about +1-2 clocks
  before the forest. Today's scorers already form u − u_outer against the next surface, so part of that is not new.
- **The forest itself:** the same depth, the same clocks.
- **Net: about +2-4 clocks.** The pair ranker cannot replace the single scorers at equal latency. At the ranking level
  it is better only on the discs.

**Cost of the wider windows [E]:**
- **99.5 % (16 / 8 / 16 / 8):**
  - 48 outer forest instances per pipeline instead of 24 (about +97k LUTs per pipeline at 4k LUTs per instance);
  - a choice over 16 (+1 level, about +1 clock);
  - the keep-nearest selection must find the nearest 16 among up to 166 clusters (99 % point, IL3) instead of 8
    among up to 8. That stage is not estimated here and may dominate.
- **99 % (8 / 4 / 16 / 8):**
  - +12 instances (+48k LUTs per pipeline);
  - +1 choice level on ID3;
  - the nearest 16 among up to 34 (ID3) for the keep-nearest stage.
- **A wider window by itself** adds no clocks.

### C. Region [M]

- **Region** of a track from its eight crossings: barrel only, disc only, or transition (both).

| surface | training rows: barrel only / disc only / transition | today, own kept: barrel only / disc only / transition (test) | today, member right |
|---|---|---|---|
| IL3 | 80 % / 0 / 20 % | 93.3 / — / 75.4 % | 97.5 / — / 95.2 % |
| IL4 | 100 % / 0 / 0 | 92.0 / — / — | 98.7 / — / — |
| ID3 | 0 / 5 % / 95 % | — / 71.0 / 89.7 % | — / 80.6 / 93.5 % |
| ID4 | 0 / 6 % / 94 % | — / 71.9 / 87.9 % | — / 80.7 / 91.2 % |

- The region input in the retrained outer forests: 0 splits on all four surfaces, so the results are identical to
  without it.
- In the pair forest it carries 0.0-0.1 % of the gain.
- **Reading:** the forests already separate the regions through tan λ and z0. A region input is not needed. Separate
  forests per region are not supported by the training rows (5-6 % disc only on ID3 / ID4).
- The low disc-only rate is the most forward tracks; there the pair ranker gains most (83.2 against 71.0 % right).

### The fit review's crossing findings (FIT_MODEL_REVIEW.md, finding 2), measured on these tables [M]

| surface | crossings without an own cluster | true helix beyond \|z\| 20.07 cm, at the nominal radius / at + 1 cm |
|---|---|---|
| IL3 | 1,776 of 26,523 | 352 (20 %) / 753 (42 %) |
| IL4 | 1,271 of 21,038 | 273 (21 %) / 497 (39 %) |

- By |η| (nominal radius):
  - IL3: 236 of 638 at 1.2-1.6, and 58 of 116 at 1.6-2.0;
  - IL4: 170 of 435 at 0.8-1.2, and 91 of 206 at 1.2-1.6.
- In the loss tables, "no own cluster" at the barrel ends is therefore largely geometric misses. A wider window cannot
  recover them.
- **Disc band 16-16.5 cm** (the OT helix there, not searched today): ID3 586 tracks (4.1 % of its crossings), ID4 615
  (6.3 %).
  - At |η| 1.6-2.0: 442 on top of 5,993 (ID3) and 573 on top of 1,739 (ID4).
  - The review finds own clusters on 67-93 % of such tracks. With them, many single-surface tracks there would have a
    pair.
- I did not change the shared crossing code.

### What ALGORITHM.md would need (for the coordinator; I do not edit it)

- **Nothing yet:** no change is adopted.
- **If the physicist adopts the 99 % outer window:**
  - the window target 99 % on IL3, IL4, ID3, ID4 (parameters in `outer_windows_pair/windows_wide.json`, today's
    procedure);
  - step-1 slots 8 / 4 / 16 / 8;
  - the outer forests `outer_windows_pair/wide0.99_{IL3,IL4,ID3,ID4}.ubj` (50 trees × depth 3, today's inputs, the
    window count on the new window);
  - the keep-nearest stage over up to 34 clusters.
- **If the disc pair ranker is adopted later:** its candidate set, inputs, label and threshold as above.

### Choices for the physicist (each with the alternative)

1. **Adopt the 99 % outer window** (slots 8 / 4 / 16 / 8), retrained outer forests: prompt z0 −1.2 ± 0.3 µm on today's
   27-fit form.
   - The declared rule picked 99.5 %. It is equal within errors and costs 12 more instances and a much larger
     keep-nearest stage.
   - Alternative: 99.5 %, or keep 98 %.
2. **The pair ranker:**
   - use it on the disc pair only (ranking level: 92.7 against 89.1 % right; both own 94.5 against 91.8 %), at about
     +2-4 clocks on that path;
   - or drop it.
   - Replacing the barrel single scorers is not supported by these numbers.
3. **The chain part of the pair ranker** (step 1 taking its choice, the 27-fit form, the five columns): next, as
   planned, for the disc pair with the singles on the barrel. That combination was not declared; it needs a one-line
   addendum.
4. **The crossing rules** (the review's fix): the disc band and the barrel ends change the denominators here and add
   pairs at |η| 1.6-2.0. Worth doing before the pair ranker's chain step.

### Deviations from the plan

- **Minor, documented:**
  - the 98 % candidates come from the exact window (0.02-0.03 % of track-surfaces differ from today's tables);
  - the evaluation's "right" uses the track's own cluster on the surface (window-independent), while the training
    label uses the candidate slots, as declared;
  - the pair ranker's threshold sits at the edge of the declared grid; the wider scan is a diagnostic only;
  - extra lines, reported and not chosen: the 99 % window (retrained and carried through the chain) and the pair
    ranker on today's 98 % window.
- **Material: none.** No test number entered a choice. The window, slots, threshold and forest size followed the
  declared rules on validation.

### Resources [M]

- Guarded jobs on the shared lane:
  - window refit 4 s;
  - candidate rebuild, 13 files in one job, about 25 s;
  - outer retraining, 3 forests sets in one job, 40 s and 1.24 GB;
  - chain, about 2.5-4 minutes per set, up to 1.1 GB;
  - pair trainings 3-6 s, up to 1.37 GB.
  3 threads.
- Outputs on the internal disk: 229 MB under `scratch_local/direct_regression_bdt/outer_windows_pair/` (22 GB free).
  WDMac: logs and the plan copy only (7.2 GB free).

### Files

- **Code (`scratch_local/direct_regression_bdt/`):**
  - `owpr.py`: `windows`, `widecand(s)`, `wstudy`, `wtrain(s)`, `region`, `ptrain`, `peval`, `pcompare`, `wchain`,
    `wcells`, `geomiss`, `owreport`;
  - the runners `run_owpr_{a,b,c,d}.sh`;
  - `combi.gather` now takes optional outer candidates and selections, with today's as the default.
- **Outputs (`outer_windows_pair/`):**
  - `windows_wide.json`;
  - `widecand_*.npz`;
  - `wstudy.json`;
  - `wide0.995*`, `wide0.99*` (forests, selections, json);
  - `region.json`;
  - `pair*` (forests, json), `peval_*.json`, `pcompare_*.json`;
  - `wchain_*.npz`, `wcells_*.json`;
  - `geomiss.json`.

## Where the track's own cluster ends up on the outer surfaces under today's step 1 (2026-11-25, 13:55-14:10 CST)

The physicist: "With the fit capable of dropping hits, now a priority is getting the right hits into the fit most
frequently in the outer layer". On a proposal to rank cluster pairs on adjacent outer layers, with the top 4 per
surface pre-selected by today's score: "Let's get those numbers first".

### Declaration (written 13:57 CST, before any number)

- **Descriptive only:** no training, no new fits, no selection. Truth is used for evaluation only.
- **Today's step 1:**
  - the outer ranker of 50 trees × depth 3 scores the slot candidates of the 98 % OT-only window;
  - the chain uses the nearest 8 / 4 / 8 / 4 candidates on IL3 / IL4 / ID3 / ID4 (a re-selection with caps; the
    candidate tables hold up to 16 / 4 / 16 / 8);
  - the top choice is kept when its score is at least 0.1.
- **Tracks:** matched OT tracks; per outer surface, the crossings (the track crosses the surface within the window's
  acceptance).
- **Where the own cluster ends up**, exclusive shares of crossings. "The own cluster" is the nearest own one when
  there are several. "Ranked" means by today's score among the slot candidates.
  - (a) the track has no own cluster on the surface;
  - (b) own cluster outside the OT-only window;
  - (c) own in the window, beyond the slots;
  - (d) own ranked 1st, score ≥ 0.1 (kept);
  - (e) own ranked 1st, score below 0.1 (the surface is left empty);
  - (f) own ranked 2nd;
  - (g) own ranked 3rd or 4th;
  - (h) own ranked 5th or lower (possible only with 8 slots).
  Also the share where the kept top cluster belongs to another particle, split by where the own one sits.
- **Coverage of a pre-selection**, per surface, among crossings with an own cluster on the surface: the own cluster
  is within the top 2 by score, the top 4 by score, the nearest 4 slots, or all slots.
- **The pair:**
  - the two innermost outer surfaces the track crosses, in the order IL3, IL4, ID3, ID4;
  - tracks with an own cluster on both;
  - the share where both own clusters are within top 4 × top 4 by score, nearest 4 × nearest 4, and all slots × all
    slots;
  - for reference, today's kept top × kept top and top 2 × top 2.
  A pre-selection of 4 is trivial where a surface has only 4 slots (IL4, ID4).
- **Slot counts and overflow:**
  - per surface, the slots of the OT-only window (candidate tables and the chain's step 1) and of the narrowed inner
    window of today's chain (step 2);
  - the share of crossings with more clusters in the window than slots.
- **Splits:**
  - |η| of the OT track in bins of 0.4, as in the dropped-cluster study;
  - pT of the OT track: below 3, 3-5, above 5 GeV;
  - class: prompt, b/c daughters, displaced (not b/c) produced beyond 5 cm.
- **Samples:** combined test (TTbar 9, 10 and H→ττ 5) with binomial standard errors; validation (TTbar 8, H→ττ 4) only
  as an agreement check.
- **Not done here:** no investigation of IL3 at |η| 1.6-2.0. That waits for the physicist.
- **Outputs:**
  - tables in `tables_outer_own_cluster.md`;
  - per-crossing arrays in `eval/cmb_AAAA_OT_BRGBL_outerown_{val,test}.npz`;
  - code: `combi.py` commands `outerown` and `ooreport`.

**One definition changed after the first numbers (14:00 CST).** "The own cluster" was declared as the nearest own
cluster. The first numbers showed that on the discs a track often has two or more own clusters among the slots (ID3
44 %, ID4 35 %; IL3 and IL4 3-4 %), and the nearest of them is often not the best-ranked one (ID3 18 %, ID4 14 %).
With the declared definition, a disc crossing whose top choice was the other own cluster counted as "own ranked
2nd": 15 % of ID3 crossings, which mostly meant the right answer.
- Now "the own cluster" is the best-ranked own cluster among the slots. Where no own cluster is among the slots, the
  nearest own one decides between (b) and (c).
- The declared-definition outputs are kept in `eval/superseded_outerown_nearest/`; the shares above are in the
  tables file.

### Answer first [M]

**Where the own cluster ends up** (combined test, matched crossings, % ± binomial error):

| surface | crossings | (a) no own cluster | (b) own outside the window | (c) beyond the slots | (d) ranked 1st, kept | (e) ranked 1st, below 0.1 | (f) 2nd | (g) 3rd-4th | (h) 5th or lower | kept top is another particle's |
|---|---|---|---|---|---|---|---|---|---|---|
| IL3 | 26,523 | 6.7 ± 0.2 | 1.6 ± 0.1 | 0.0 | **90.9 ± 0.2** | 0.2 | 0.5 | 0.1 | 0.0 | 2.6 ± 0.1 |
| IL4 | 21,038 | 6.0 ± 0.2 | 1.5 ± 0.1 | 0.0 | **92.0 ± 0.2** | 0.0 | 0.4 | 0.0 | 0.0 | 1.3 ± 0.1 |
| ID3 | 14,319 | 5.7 ± 0.2 | 1.8 ± 0.1 | 0.1 | **89.2 ± 0.3** | 0.6 | 1.7 | 0.6 | 0.2 | 5.8 ± 0.2 |
| ID4 | 9,762 | 6.0 ± 0.2 | 1.8 ± 0.1 | 0.3 | **87.2 ± 0.3** | 0.5 | 3.0 | 1.1 | — | 8.5 ± 0.3 |

- **Prompt tracks:** kept own 93.0 / 93.3 / 95.2 / 94.1 % (IL3 / IL4 / ID3 / ID4).
  - No own cluster: 4.9 / 5.0 / 0.2 / 0.1 %, so the barrel layers miss 5 % of crossings and the discs almost none.
  - Ranking order: 0.6 / 0.3 / 2.4 / 3.6 %.
- **Displaced tracks produced beyond 5 cm:** no own cluster on 41-71 % of crossings. The kept top is another
  particle's on 12-46 %. For them the lever is the skip, not the ranking.
- **The kept top is another particle's** on 2.6 / 1.3 / 5.8 / 8.5 % of crossings. On every surface the largest part
  is surfaces with no own cluster (1.5 / 0.6 / 2.7 / 3.4 %). Then the own cluster ranked lower (0.6 / 0.4 / 2.1 /
  3.8 %), then the own cluster outside the window (0.5 / 0.2 / 0.9 / 0.9 %).
- **By |η|:**
  - the barrel layers lose their own cluster towards their ends: no own cluster on IL3 is 4 % centrally, 15 % at |η|
    1.2-1.6 and 39 % at 1.6-2.0 (297 crossings); on IL4, 27 % at 1.2-1.6;
  - the disc ranking loss grows with |η|: ID4 4.3 % at 2.0-2.4 and 6.8 % above 2.4.
  IL3 at |η| 1.6-2.0 is listed, not investigated.
- **By pT:** above 5 GeV slightly more crossings have no own cluster (IL3 9.2 against 6.5 % below 3 GeV). The other
  shares hardly move.

**Coverage of a pre-selection** (crossings with an own cluster on the surface):

| surface | slots | top 2 by score | top 4 by score | nearest 4 | all slots |
|---|---|---|---|---|---|
| IL3 | 8 | 98.2 ± 0.1 | 98.3 ± 0.1 | 98.3 ± 0.1 | 98.3 ± 0.1 |
| IL4 | 4 | 98.3 ± 0.1 | 98.4 (trivial: = all slots) | 98.4 (trivial) | 98.4 ± 0.1 |
| ID3 | 8 | 97.1 ± 0.1 | 97.8 ± 0.1 | 97.2 ± 0.1 | 97.9 ± 0.1 |
| ID4 | 4 | 96.5 ± 0.2 | 97.7 (trivial: = all slots) | 97.7 (trivial) | 97.7 ± 0.2 |

The top 4 by score cover as much as all 8 slots on IL3 and ID3. On ID3 they beat the nearest 4 (97.8 against 97.2 %).

**The pair** (the two innermost outer surfaces crossed; tracks with an own cluster on both):

| pair | tracks | kept top × kept top (today) | top 2 × top 2 | top 4 × top 4 | nearest 4 × nearest 4 | all slots × all slots |
|---|---|---|---|---|---|---|
| IL3 + IL4 | 19,138 | 97.5 ± 0.1 | 98.2 ± 0.1 | 98.2 ± 0.1 | 98.2 ± 0.1 | 98.2 ± 0.1 |
| ID3 + ID4 | 9,100 | 91.8 ± 0.3 | 95.6 ± 0.2 | 97.0 ± 0.2 | 96.4 ± 0.2 | 97.2 ± 0.2 |
| all | 28,238 | 95.7 ± 0.1 | 97.4 ± 0.1 | 97.8 ± 0.1 | 97.6 ± 0.1 | 97.9 ± 0.1 |

- **Only two pair types occur:** IL3 + IL4 and ID3 + ID4. No track crosses a barrel layer and a disc as its two
  innermost outer surfaces.
- **Most tracks at |η| 1.2-2.0 cross only one outer surface:** 83 % at 1.2-1.6, 72 % at 1.6-2.0, 22 % at 0.8-1.2.
  There is no pair to rank there.
- **By |η|:** the ID3 + ID4 room is largest forward. At |η| 2.0-2.4 today's 91.2 % compares with 96.9 % for top 4 ×
  top 4; above 2.4, 89.3 % with 96.3 %.
- On IL4 and ID4 a pre-selection of 4 is the whole slot list.

**Slots and overflow.** I checked the code and logs for what the chain uses:
- **Step 1:** the ranker's forests (`rkmx_out_d3_n50`) were re-selected to `rkmx_out_d3_n50c` with caps 64, 32, 8, 4,
  64, 32, 8, 4 (`rank.py resel`; `logs/rankscan.log`).
  - On the outer surfaces the chain uses the nearest 8 / 4 / 8 / 4 of the OT-only window.
  - It does not use the candidate tables' 16 / 4 / 16 / 8 (`drb.SLOTS`). That count is the one-step form's, and IL1
    64, IL2 32, ID1 64, ID2 32 there.
  - The step-1 inner selection is not used by the chain.
- **Step 2:** 8 / 4 / 8 / 4 on IL1 / IL2 / ID1 / ID2 in the narrowed window (`pricecond.SLOTS`; the model names carry
  `slots8-4-8-4`).

| surface | window | slots | overflow (more clusters in the window than slots) |
|---|---|---|---|
| IL3 / IL4 / ID3 / ID4 | OT-only, today's step 1 | 8 / 4 / 8 / 4 | 0.8 / 0.4 / 20.0 / 29.2 % |
| IL3 / IL4 / ID3 / ID4 | OT-only, candidate tables | 16 / 4 / 16 / 8 | 0.1 / 0.4 / 3.0 / 6.6 % |
| IL1 / IL2 / ID1 / ID2 | narrowed, today's step 2 | 8 / 4 / 8 / 4 | 49.0 / 25.1 / 20.3 / 27.7 % |
| IL1 / IL2 / ID1 / ID2 | OT-only, candidate tables (not used by the chain) | 64 / 32 / 64 / 32 | 19.3 / 2.4 / 0.1 / 2.2 % |

On ID3 and ID4 the window overflows 20-29 % of the time, yet the own cluster is beyond the slots on only 0.1-0.3 % of
crossings. The slots fill nearest first, and the own cluster is near.

### Which lever matters most, per surface (plain reading)

The loss is the share of crossings where the own cluster exists but is not kept.

| surface | ranking order (f + g + h) | the window (b) | the 0.1 threshold (e) | the slots (c) | no own cluster (a): no selection lever |
|---|---|---|---|---|---|
| IL3 | 0.6 % | **1.6 %** | 0.2 % | 0.0 % | 6.7 % (39 % at \|η\| 1.6-2.0) |
| IL4 | 0.4 % | **1.5 %** | 0.0 % | 0.0 % | 6.0 % |
| ID3 | **2.5 %** | 1.8 % | 0.6 % | 0.1 % | 5.7 % |
| ID4 | **4.1 %** (6.8 % above \|η\| 2.4) | 1.8 % | 0.5 % | 0.3 % | 6.0 % |

- **IL3 and IL4: the window.** The own cluster is outside the OT-only window 1.5-1.6 % of the time, about three times
  the ranking loss. The threshold and the slots do not matter.
- **ID3 and ID4: the ranking order,** then the window. A pair ranker over top 4 × top 4 could lift ID3 + ID4 from
  91.8 % to at most 97.0 % (+5.2 points on 9,100 tracks; +5.7 at |η| 2.0-2.4). For IL3 + IL4 it could gain at most
  +0.7 points. Top 2 × top 2 already reaches 95.6 % on the discs.
- **What no ranker can recover:** about 2 % per surface is outside the window or the slots; only a wider window
  reaches it. The 6 % without an own cluster is for the skip in the final fit to handle.
- **These are upper bounds:** whether a pair ranker reaches them is not measured. On the discs, two own clusters are
  common (44 % of ID3 crossings), so "right" often has two answers there.

### Deviations, resources, files

- **Deviations:**
  - the own-cluster definition, changed after the first numbers (above; minor, documented);
  - the errors are binomial, not event bootstrap, as declared.
  - No training, fits or selection.
- **Validation as the agreement check:** over 872 shares with at least 200 crossings in both sets, the median |test −
  validation| is 0.77 combined errors and 6.9 % of the shares are beyond 2. The largest is 4.3, for the kept top
  being another particle's on ID4 above 5 GeV. Agreement is within statistics, with slightly more tails than
  Gaussian.
- **The recomputed scores** reproduce the stored selection on 100 % of the outer entries.
- **Resources:** 5 guarded jobs of 2-3 s each, under 0.4 GB; WDMac 7.6 GB free (the floor is 5 GB).
- **Files:**
  - tables: `doc-archive/br-gbl/tables_outer_own_cluster.md`;
  - code: `scratch_local/direct_regression_bdt/combi.py` (`outerown`, `ooreport`) and `run_outerown.sh`;
  - WDMac `eval/`: `cmb_AAAA_OT_BRGBL_outerown_{val,test}.npz`, `..._outerown_report.md`,
    `..._outerown_counts_{val,test}.json`, and the superseded first outputs in `eval/superseded_outerown_nearest/`.

## The outer skip in the final fit only, and which clusters get dropped (2026-11-25, 09:45-10:30 CST)

The coordinator's go-ahead (09:45 CST) for the study recommended in the section below, and the physicist's additions
(09:5x CST): "I need a clear idea of which clusters most often need to be dropped, and yes finish the top/skip x
top/skip (16 fits)."

- **Plan:** `COMBINATORICS_PLAN.md`, second addendum (written 09:55 CST, before any number) and third addendum (10:15
  CST). Frozen copies: `logs/COMBINATORICS_PLAN_with_addendum2_2026-11-25_0955.md` and
  `logs/COMBINATORICS_PLAN_with_addendum3_2026-11-25_1015.md`.
- **Timing of the third addendum:** the physicist's additions reached me after the second addendum's numbers. The
  16-fit pairing was already declared there and computed as declared; making it primary changes no number or rule.
- Truth is used for evaluation only. The test files (TTbar 9, 10, H→ττ 5) made no choice; the validation files
  (TTbar 8, H→ττ 4) only tuned the declared secondary price.

**The form.** Step 1, the inner candidates, step 2 and the displaced ranker are today's (outer "top", 0.1 threshold).
Only the final fit may leave out an outer surface of the outer pair: the two innermost outer surfaces, in the order
IL3, IL4, ID3, ID4, where the step-1 top choice is above 0.1. The measured form of the section below reruns step 1
and the inner search for each outer combination; it is called "with step 1 rerun" here.

### Answer first

1. **The outer skip survives in the final fit only, with inner "top, second or skip".** Combined test, change
   against today's pairing (outer "top" × inner "top, second or skip"), ± paired error:

   | pairing | final fits | prompt z0 core | prompt z0 95 % | b/c d0 | prompt d0 | displaced d0 |
   |---|---|---|---|---|---|---|
   | today | 9 | 92.1 µm | 1,194 µm | 21.9 µm | 38.2 µm | 554 µm |
   | **outer "top or skip, never both", final fit only × inner "top, second or skip"** | **27** | **−1.6 ± 0.2** | **−381 ± 57** | −0.7 ± 0.4 | **−0.5 ± 0.1** | **−47 ± 19** |
   | outer "top or skip", final fit only × inner "top, second or skip" | 36 | −1.6 ± 0.2 | −386 ± 57 | −0.7 ± 0.4 | −0.5 ± 0.1 | −47 ± 19 |
   | outer "top or skip", final fit only × inner "top or skip" | 16 | +0.1 ± 0.4 | −358 ± 59 | +0.1 ± 0.5 | +0.2 ± 0.1 | −31 ± 22 |
   | outer "top or skip", step 1 rerun × inner "top, second or skip" | 36 | −2.5 ± 0.3 | −370 ± 57 | −1.1 ± 0.5 | −0.7 ± 0.1 | −55 ± 20 |
   | outer "top or skip", step 1 rerun × inner "top or skip" | 16 | −0.7 ± 0.4 | −354 ± 58 | −0.4 ± 0.5 | −0.0 ± 0.1 | −51 ± 25 |

   - **The 27-fit pairing passes the declared rule** on four columns (prompt z0 core, 95 % width, prompt d0, displaced
     d0) and is worse on none. TTbar and H→ττ agree (prompt z0 −1.5 ± 0.2 and −1.7 ± 0.5); so does validation
     (−1.3 ± 0.3).
   - **It keeps of the step-1-rerun form's gain:** 63 % of the prompt z0 core, all of the 95 % width (103 %), 86 % of
     displaced d0, 62 % of prompt d0, 68 % of b/c d0.
   - **Skipping both outer surfaces adds nothing** (36 against 27 fits: +0.0 ± 0.0 µm prompt z0, +5 ± 3 µm 95 % width,
     0 µm displaced). The reduced form, declared before the numbers, is the one to take.
   - **The 16-fit pairing (outer and inner "top or skip"),** primary at the physicist's request:
     - final fit only, it gains the 95 % width only (−358 ± 59 µm) and passes the rule on that column alone. It
       loses the inner second's prompt core gain (+1.7 ± 0.4 µm against the 36);
     - with step 1 rerun, it passes on two columns (95 % width, displaced d0).
     - Neither form is cheaper in DSPs than the final-fit-only 36 (next point).
2. **Cost [E], per unit (2 pipelines), on the final tables' basis:**

   | pairing | DSPs | LUTs | final fit and choice, clocks at 360 MHz | VP1802 units per board | VU13P units per board |
   |---|---|---|---|---|---|
   | today | 2,340 | 266k | 33-41 | 3 | 1 (2 at the lower estimates) |
   | **outer "top or skip, never both", final fit only × inner "top, second or skip" (27)** | **5,830** | **286k** | **34-42** | **2; 3 at the lower estimate (96-102 % of the DSPs)** | **1 (2 only marginally at the lower estimates: 71 % LUTs)** |
   | outer "top or skip", final fit only × inner "top, second or skip" (36) | 7,160 | 296k | 35-43 | 2 | 1 |
   | outer "top or skip", final fit only × inner "top or skip" (16) | 7,160 | 274k | 32-40 | 2 | 1 |
   | outer "top or skip", step 1 rerun × inner "top, second or skip" (36) | 9,360 | 1,064k | (4 parallel step 2) | 1 | 0 |
   | outer "top or skip", step 1 rerun × inner "top or skip" (16) | 8,400 | 1,056k | (4 parallel step 2) | 1 | 0 |

   - No extra forests, fetch or store copies in the final-fit-only forms. The DSPs grow with the number of surface
     patterns (one coefficient set and one χ² each): 12 patterns for the 27-fit form, 16 for the others, 4 today.
   - **The VP1802 becomes DSP-bound.** 3 units on 4 pipelines need 13,700-14,600 of its 14,352 DSPs. LUTs (49-62 %)
     and UltraRAM do not bind.
3. **Which clusters get dropped** (test, all matched tracks; the denominator is the tracks whose top choice has a
   cluster on that surface):
   - **The outer skips sit on IL3 and on the outer discs:** IL3 1.9 %, IL4 0.7 %, ID3 2.7 %, ID4 3.4 % of top choices
     (final fit only × inner "top, second or skip"; the 27-fit form is within 0.3 points). The inner skips are IL1
     2.4 %, IL2 2.0 %, ID1 2.0 %, ID2 1.4 % (today 2.8, 2.6, 2.9, 2.2 %).
   - **Skips grow with |η|, and with production radius.** Displaced tracks produced beyond 5 cm skip IL1 34 %, IL2
     28 %, ID1 24 % and IL3 12 %; prompt tracks skip 0.6-2.8 % per surface.
   - **What the skipped top choice was differs by surface:**
     - on ID3 and ID4 it is mostly another particle's cluster while the own cluster is among the slots (41 % and 58 %);
     - on IL1 it is mostly a surface with no own cluster (42 %);
     - on IL3 it is half the time the own cluster (50 %).
   - **The ranking, outer skip against today** (the 36's gain; contributions to the change in today's width):
     - **prompt z0 core (−1.6 µm in all):** IL3 carries about 1.0 µm, mostly at |η| 0.8-1.6, whether its top choice
       was own (−0.47), another particle's with the own cluster in the slots (−0.32) or with no own cluster (−0.20);
     - **prompt z0 95 % width (−386 µm):** ID4 with another particle's cluster on top and the own cluster in the slots
       (−107, of which −90 at |η| 2.0-2.4); IL3 with no own cluster (−92); ID3 the same as ID4 (−68, mostly |η|
       1.6-2.0);
     - **displaced d0 (−47 µm):** IL3 with no own cluster (−21).
   - **The ranking, every skip against the top on every surface** (outer and inner "top or skip", final fit only; in
     all −2.4 µm prompt z0, −839 µm 95 %, −343 µm displaced d0):
     - **prompt:** IL1 with another particle's cluster on top and the own cluster in the slots, at |η| 1.2-2.0
       (−0.68 µm core, −413 µm 95 %); then IL2 the same (−0.45 µm core);
     - **displaced:** IL1 with no own cluster (−159 µm), i.e. tracks produced beyond IL1.
   - **The truth view:**
     - the top choice is not the own cluster for 1-9 % of top choices: least on IL4 (1.3 %), most on ID4 (8.9 %);
     - leaving out a top choice that is not own brings the fit closer to the truth in 45-83 % of cases (IL1 with the
       own cluster in the slots: 83 %);
     - leaving out an own one does so in 27 % (IL1) to 49 %;
     - with the true own clusters on every surface, leaving one out is closer in 27-49 %, median change ≥ 0. Own
       clusters do not hurt on average, so a "merged" own cluster is not a visible effect. (It cannot be separated
       here: each cluster carries one particle index.)
   - **One anomaly, flagged and not checked:** IL3 at |η| 1.6-2.0, the end of the barrel layer (190 test tracks). The
     selection skips it 54 % of the time (59 % on validation, 50 of 57 own clusters). Yet leaving it out brings the fit
     closer to the truth in only 38 %. Its χ² is large there, which points to a mis-modelled measurement error or
     ladder-bit radius at the barrel end.
4. **The drag reading of the section below is confirmed, with a correction.**
   - Outer "top or second" in the final fit only beats outer "top or second" with step 1 rerun by 1.9 ± 0.3 µm
     prompt z0, 498 ± 95 µm 95 % width and 61 ± 23 µm displaced d0. It also beats today (−1.4 ± 0.2 µm).
   - On the 12.7 % of prompt tracks where the step-1-rerun form keeps an outer second, that second is own 87.0 % of
     the time (today's top there: 88.1 %), so it is not mostly wrong.
   - What goes wrong is the inner side: the inner top candidate after the moved step 1 is own 85.9 % against 91.3 %,
     and the kept inner clusters 84.7 % against 87.8 %.
   - In the final fit only, the kept outer second is own 96.5 % (top 88.6 %).
5. **Coefficient tables:**
   - Every pattern the outer skips create gets a fixed set. For most tracks it is a set computed from the model:
     59-94 % of the tracks of each outer-skip combination fall in bins with fewer than 20 training tracks (33 % for
     the combination that also skips both inner surfaces, where many tracks have no surface left).
   - This is the same fallback that serves today's inner skips (72-88 %) and 20.1 % of today's top-choice fits. On the
     kept fits, 21.2 % of tracks use a model-computed set, against 20.7 % today.
   - The model was fitted on the training files, so no set uses validation or test data; no table was rebuilt.

### The decision for the physicist

**Does this replace today's selection?** On resolution, yes: outer "top or skip, never both" in the final fit only ×
inner "top, second or skip" (27 final fits) meets the declared rule on four columns, and no column is worse.

**At what cost [E]:**
- +3,490 DSPs and +20k LUTs per unit (5,830 against 2,340 DSPs), +1 clock, 299 against 143 coefficient UltraRAM per
  pair of pipelines;
- VU13P: 1 unit per board, as today; the lower-estimate 2 units would now need 71 % of the LUTs, just over the 70 %
  guide;
- VP1802: 3 units per board only at the lower estimate; at the upper estimate the DSPs bind, and that means 2 units
  and 81 boards instead of 54.

**My recommendation:** adopt it as the new baseline, with the VP1802 DSP margin as an open item. At the upper
estimate 3 units are about 230 DSPs over. Two ways to close that, neither estimated carefully:
- build about 250 of the multiplications in LUTs: very roughly 0.1M LUTs, 3 points of the device, against 8-21
  points of LUT headroom at 3 units;
- a cheaper χ² arithmetic for a surface left out of the full fit.

**Alternatives:**
- keep today's selection;
- take the 36-fit form: no better, and 1,330 more DSPs.

### What was built

- `combi.py finalskip`: today's step 1, candidate rebuild and scoring, as for the outer top-only combination (the 9
  inner fits reproduce the stored ones exactly). Then the final fit for 7 outer combinations × 9 inner = 63 fits per
  track:
  - outer combinations `00`, `02`, `20`, `22` ("top or skip");
  - outer combinations `01`, `10`, `11` (the diagnostic "top or second").
  Each fit also records which coefficient sets it addresses and which tracks sit on a model-computed set.
- `fscells`: the picks (χ² + 100 × skips by choice), the evaluation (200 event-bootstrap draws, paired), the declared
  secondary (validation first), the mechanism check and the drag check.
- `dropfits`: the top choice on every surface and the true own clusters on every surface, each refitted without each
  surface (18 fits).
- `dropped`: the skip shares, what each skipped cluster was, the truth view and the rankings.
- Runners: `run_finalskip.sh`, `run_dropped.sh`, through `lane_run.sh`.

### Results, combined test [M]

Value, and change against today ± paired error, µm:

| pairing | prompt z0 core | prompt z0 95 % | b/c d0 | prompt d0 | displaced d0 | displaced, not b/c, d0 |
|---|---|---|---|---|---|---|
| today: outer top × inner top, second or skip | 92.1 | 1194 | 21.9 | 38.2 | 554 | 1372 |
| outer top or skip, never both, in the final fit only × inner top, second or skip | 90.6 (−1.6 ± 0.2) | 813 (−381 ± 57) | 21.1 (−0.7 ± 0.4) | 37.7 (−0.5 ± 0.1) | 507 (−47 ± 19) | 1262 (−109 ± 37) |
| outer top or skip in the final fit only × inner top, second or skip | 90.6 (−1.6 ± 0.2) | 808 (−386 ± 57) | 21.1 (−0.7 ± 0.4) | 37.7 (−0.5 ± 0.1) | 507 (−47 ± 19) | 1266 (−106 ± 37) |
| outer top or skip in the final fit only × inner top or skip | 92.3 (+0.1 ± 0.4) | 836 (−358 ± 59) | 21.9 (+0.1 ± 0.5) | 38.4 (+0.2 ± 0.1) | 523 (−31 ± 22) | 1280 (−92 ± 46) |
| outer top or second in the final fit only × inner top, second or skip (diagnostic) | 90.8 (−1.4 ± 0.2) | 872 (−323 ± 54) | 21.2 (−0.7 ± 0.3) | 37.9 (−0.3 ± 0.1) | 527 (−27 ± 15) | 1306 (−66 ± 30) |
| outer top or skip with step 1 rerun × inner top, second or skip | 89.7 (−2.5 ± 0.3) | 825 (−370 ± 57) | 20.8 (−1.1 ± 0.5) | 37.5 (−0.7 ± 0.1) | 499 (−55 ± 20) | 1230 (−141 ± 43) |
| outer top or skip with step 1 rerun × inner top or skip | 91.4 (−0.7 ± 0.4) | 840 (−354 ± 58) | 21.4 (−0.4 ± 0.5) | 38.1 (−0.0 ± 0.1) | 503 (−51 ± 25) | 1258 (−113 ± 55) |
| outer top or second with step 1 rerun × inner top, second or skip | 92.7 (+0.5 ± 0.3) | 1369 (+175 ± 81) | 21.4 (−0.5 ± 0.5) | 38.3 (+0.1 ± 0.1) | 589 (+34 ± 22) | 1452 (+80 ± 46) |
| seedlessRefit | 89.8 | 1492 | 19.8 | 36.4 | 418 | 1040 |

- Prompt 1/R, φ0 and tan λ cores: the final-fit-only 27 and 36 improve all three (1/R −0.08 × 10⁻⁵ /cm, φ0 −0.02
  mrad, tan λ −0.07 × 10⁻³, each beyond 5 paired errors), like the step-1-rerun form.
- Own-cluster fractions (27-fit form against today): outer own kept 0.958 against 0.964; kept outer not own 0.027
  against 0.039; inner unchanged. χ² tail (p < 1 %) 15.7 % against 17.3 %.
- **Against the step-1-rerun form, same inner option** (option minus that form; combined test):
  - 27 against step-1-rerun 36: +0.9 ± 0.2 µm prompt z0, −12 ± 12 µm 95 %, +0.3 ± 0.3 µm b/c d0, +0.3 ± 0.1 µm
    prompt d0, +8 ± 13 µm displaced d0;
  - final-fit-only 16 against step-1-rerun 16: +0.8 ± 0.2, −4 ± 12, +0.5 ± 0.4, +0.2 ± 0.1, +20 ± 14.
- **Per sample (change against today), the 27-fit form:**
  - TTbar: prompt z0 −1.5 ± 0.2, 95 % −409 ± 66, b/c −0.7 ± 0.4, prompt d0 −0.4 ± 0.1, displaced −52 ± 20;
  - H→ττ: −1.7 ± 0.5, −381 ± 131, prompt d0 −0.5 ± 0.2, displaced −89 ± 96 (25 b/c daughters, no width).
- All tables, both samples and the secondary: `eval/cmb_AAAA_OT_BRGBL_finalskip_report.md`.

### Against the declared rule [M]

Better than today beyond 2 paired errors on one of the five columns, worse beyond 2 on none; combined test:

| pairing | better beyond 2 errors | worse beyond 2 errors | changes the recommendation |
|---|---|---|---|
| outer top or skip, never both, in the final fit only × inner top, second or skip | prompt z0 core, 95 %, displaced d0, prompt d0 | — | **yes** |
| outer top or skip in the final fit only × inner top, second or skip | prompt z0 core, 95 %, displaced d0, prompt d0 | — | **yes** |
| outer top or skip in the final fit only × inner top or skip | prompt z0 95 % | — | **yes** (one column) |
| outer top or skip with step 1 rerun × inner top or skip (from the section below) | prompt z0 95 %, displaced d0 | — | yes (two columns) |

**Secondary (one price per option, tuned on validation):** all three final-fit-only options keep 100 (admissible 100
and 200; 200 gives up 30-40 µm of displaced d0 on validation).

### Which clusters get dropped [M; truth for evaluation only]

The denominator is the tracks whose top choice has a cluster on that surface:
- outer surfaces: the step-1 top choice (≥ 0.1);
- inner surfaces: the inner top choice after the kept outer combination's step 1.
A skip means the kept fit has no cluster there. All counts are for matched test tracks.

**Skip share per surface** (skips in brackets):

| selection | tracks with any skip | IL1 | IL2 | IL3 | IL4 | ID1 | ID2 | ID3 | ID4 |
|---|---|---|---|---|---|---|---|---|---|
| today | 5.4 % | 2.8 % (1157) | 2.6 % (834) | — | — | 2.9 % (617) | 2.2 % (381) | — | — |
| outer top or skip, step 1 rerun × inner top, second or skip | 6.6 % | 1.8 % (738) | 1.7 % (565) | 2.2 % (542) | 0.9 % (172) | 1.4 % (291) | 0.8 % (132) | 3.8 % (517) | 3.8 % (358) |
| outer top or skip, step 1 rerun × inner top or skip | 7.8 % | 2.7 % (1088) | 2.3 % (760) | 2.2 % (550) | 0.9 % (177) | 1.6 % (342) | 0.9 % (148) | 3.9 % (529) | 4.0 % (375) |
| outer top or skip, final fit only × inner top, second or skip | 6.5 % | 2.4 % (971) | 2.0 % (651) | 1.9 % (463) | 0.7 % (141) | 2.0 % (422) | 1.4 % (246) | 2.7 % (367) | 3.4 % (322) |
| outer top or skip, final fit only × inner top or skip | 7.7 % | 3.4 % (1373) | 2.7 % (867) | 1.8 % (452) | 0.7 % (139) | 2.3 % (495) | 1.6 % (287) | 2.7 % (367) | 3.3 % (306) |
| outer top or skip, never both, final fit only × inner top, second or skip | 6.5 % | 2.4 % (986) | 2.0 % (651) | 1.9 % (461) | 0.7 % (141) | 2.1 % (437) | 1.5 % (258) | 2.5 % (347) | 3.1 % (291) |

**By class, outer "top or skip" in the final fit only × inner "top, second or skip":**

| class | IL1 | IL2 | IL3 | IL4 | ID1 | ID2 | ID3 | ID4 |
|---|---|---|---|---|---|---|---|---|
| prompt | 1.6 % | 1.6 % | 1.6 % | 0.6 % | 1.1 % | 0.7 % | 1.9 % | 2.8 % |
| b/c daughters | 3.6 % | 1.6 % | 3.1 % | 2.3 % | 1.9 % | 0.8 % | 2.0 % | 3.0 % |
| displaced, not b/c, 1-5 mm | 1.5 % | 0.4 % | 2.0 % | 0.6 % | 1.1 % | 0.0 % | 1.6 % | 4.0 % |
| displaced, not b/c, 5-20 mm | 3.9 % | 3.8 % | 1.4 % | 0.0 % | 2.1 % | 0.8 % | 1.1 % | 3.8 % |
| displaced, not b/c, 2-5 cm | 20.0 % | 2.5 % | 1.9 % | 0.4 % | 4.4 % | 2.1 % | 3.3 % | 4.8 % |
| displaced, not b/c, beyond 5 cm | 33.9 % | 27.5 % | 11.5 % | 4.0 % | 23.6 % | 16.6 % | 17.1 % | 12.5 % |

**By |η| of the OT track, the same selection** (— = no top choice there):

| \|η\| | IL1 | IL2 | IL3 | IL4 | ID1 | ID2 | ID3 | ID4 |
|---|---|---|---|---|---|---|---|---|
| 0.0-0.4 | 0.6 % | 0.5 % | 0.7 % | 0.4 % | — | — | — | — |
| 0.4-0.8 | 1.2 % | 0.6 % | 0.8 % | 0.6 % | 0.0 % | — | — | — |
| 0.8-1.2 | 1.8 % | 1.2 % | 1.5 % | 1.1 % | 0.6 % | 0.0 % | — | — |
| 1.2-1.6 | 3.9 % | 3.2 % | 4.1 % | 3.3 % | 1.4 % | 0.8 % | 0.0 % | — |
| 1.6-2.0 | 3.8 % | 5.1 % | **54.2 %** (104 of 192) | — | 1.6 % | 0.8 % | 2.6 % | 1.4 % |
| 2.0-2.4 | 3.1 % | 5.5 % | — | — | 2.9 % | 2.2 % | 2.7 % | 3.9 % |
| above 2.4 | 3.7 % | (1 track) | — | — | 3.4 % | 2.8 % | 4.7 % | 4.3 % |

**By pT:** slightly more skips above 10 GeV (IL1 4.2 %, IL3 3.8 %, IL4 3.2 %, ID3 4.7 %) than below 3 GeV (2.3, 1.8,
0.6, 2.6 %).

**What the skipped top choices were** (same selection; counts in the order: own / another particle's with the own
cluster in the slots / another particle's with the own cluster on the surface but not in the slots / no own cluster
on the surface):

| | IL1 | IL2 | IL3 | IL4 | ID1 | ID2 | ID3 | ID4 |
|---|---|---|---|---|---|---|---|---|
| today | 412 / 119 / 202 / 424 | 434 / 49 / 116 / 235 | — | — | 248 / 70 / 113 / 186 | 99 / 42 / 101 / 139 | — | — |
| outer top or skip, final fit only × inner top, second or skip | 266 / 99 / 200 / 406 | 289 / 28 / 105 / 229 | 233 / 63 / 19 / 148 | 49 / 19 / 7 / 66 | 114 / 50 / 94 / 164 | 24 / 27 / 80 / 115 | 91 / 150 / 34 / 92 | 48 / 188 / 33 / 53 |
| outer top or skip, final fit only × inner top or skip | 327 / 351 / 219 / 476 | 331 / 186 / 111 / 239 | 240 / 58 / 18 / 136 | 50 / 19 / 4 / 66 | 134 / 69 / 105 / 187 | 29 / 53 / 83 / 122 | 97 / 142 / 36 / 92 | 46 / 178 / 29 / 53 |
| outer top or skip, step 1 rerun × inner top, second or skip | 232 / 87 / 122 / 297 | 270 / 24 / 85 / 186 | 259 / 71 / 37 / 175 | 68 / 35 / 12 / 57 | 109 / 37 / 50 / 95 | 29 / 18 / 31 / 54 | 191 / 149 / 53 / 124 | 79 / 186 / 28 / 65 |

- **On ID3 and ID4** the skipped top choice is mostly another particle's cluster with the own cluster among the slots
  (41 %, 58 %). A second choice there would often have been right, which fits the gain of the diagnostic outer "top
  or second" in the final fit only.
- **On IL3** half are own clusters. They are concentrated at |η| 1.2-2.0 and dominated by the barrel-end anomaly
  (IL3 at |η| 1.6-2.0).
- **The step-1-rerun form skips own ID3 clusters twice as often as the final-fit-only form** (191 against 91).

**Truth view** (top choice on every surface, refitted without each surface; class column: z0 for prompt tracks, d0
otherwise; all matched tracks):

| surface | top choices | top choice not own (prompt) | leaving the top choice out is closer to the truth: own / another's, own in slots / another's, own not in slots / no own | true own clusters: leaving one out is closer (median change of the residual) |
|---|---|---|---|---|
| IL1 | 40,929 | 5.3 % (3.2 %) | 27 % / 83 % / 60 % / 70 % | 27 % (+38 µm) |
| IL2 | 32,687 | 3.1 % (1.9 %) | 43 % / 79 % / 63 % / 65 % | 43 % (+1.5 µm) |
| IL3 | 24,800 | 2.7 % (1.8 %) | 47 % / 65 % / 50 % / 70 % | 47 % (+0.3 µm) |
| IL4 | 19,611 | 1.3 % (0.9 %) | 49 % / 75 % / 63 % / 72 % | 48 % (+0.1 µm) |
| ID1 | 21,300 | 4.3 % (2.0 %) | 49 % / 64 % / 55 % / 61 % | 49 % (+0.1 µm) |
| ID2 | 17,504 | 5.1 % (2.4 %) | 48 % / 58 % / 46 % / 55 % | 48 % (+0.3 µm) |
| ID3 | 13,609 | 6.1 % (3.0 %) | 45 % / 53 % / 50 % / 51 % | 45 % (+2.0 µm) |
| ID4 | 9,349 | 8.9 % (4.7 %) | 47 % / 56 % / 44 % / 45 % | 47 % (+1.6 µm) |

- Not-own top choices are the ones whose removal helps, most clearly on the barrel layers (50-83 %). On the discs it
  is closer to a coin toss (44-64 %).
- Own clusters do not hurt on average, neither the top choice nor the true cluster (leaving one out is closer in
  27-49 %, median change ≥ 0). By |η| this holds in every bin with more than 100 tracks (22-52 %, IL1 lowest).
- **IL3 at |η| 1.6-2.0** (190 tracks): top choice not own 7.4 %, leaving it out closer in 38 %. Yet the selection
  skips it 54 %. A large χ² from correctly assigned clusters there points to the tables or the measurement error at
  the barrel end (not checked; see the answer).

**Ranking: which skips carry the gain** (contribution = the change of the reference's width when only that group's
tracks take the option's estimate; groups by skipped surface and what the skipped cluster was; test):

- **Every skip, against the top on every surface** (outer and inner "top or skip", final fit only; in all prompt z0
  −2.41 µm, 95 % −839 µm, displaced d0 −343 µm):

  | group | tracks | prompt z0 core | prompt z0 95 % | displaced d0 |
  |---|---|---|---|---|
  | IL1, another particle's cluster, own in the slots | 292 | −0.68 | −413 | −12 |
  | IL2, another particle's cluster, own in the slots | 143 | −0.45 | −107 | −11 |
  | IL1, no own cluster | 363 | −0.41 | −175 | −159 |
  | IL2, no own cluster | 169 | −0.31 | −66 | −37 |
  | IL3, another particle's cluster, own in the slots | 51 | −0.18 | −17 | −4.5 |
  | IL3, no own cluster | 107 | −0.17 | −99 | −8 |
  | IL1, another particle's cluster, own not in the slots | 99 | −0.12 | −125 | 0 |
  | IL1 and IL2, no own cluster | 36 | 0.00 | 0 | −23 |
  | ID1, no own cluster | 120 | 0.00 | 0 | −22 |

  With |η|: IL1 with another particle's cluster at |η| 1.2-1.6 and 1.6-2.0 gives −0.30 and −0.23 µm core and −217
  and −177 µm 95 %. IL1 with no own cluster at |η| 0.8-2.4 gives −24 to −50 µm displaced d0 per bin.
- **The outer skip, against today** (outer "top or skip" in the final fit only × inner "top, second or skip"; in all
  −1.58 µm, −386 µm, −47 µm):

  | group | tracks | prompt z0 core | prompt z0 95 % | displaced d0 |
  |---|---|---|---|---|
  | IL3, own cluster | 217 | −0.47 | −56 | +3 |
  | IL3, another particle's cluster, own in the slots | 63 | −0.32 | −45 | −7 |
  | IL3, no own cluster | 138 | −0.20 | −92 | −21 |
  | ID4, another particle's cluster, own in the slots | 168 | −0.12 | −107 | −1 |
  | IL4, no own cluster | 60 | −0.12 | −50 | −7 |
  | IL4, own cluster | 45 | −0.11 | −6 | 0 |
  | ID3, another particle's cluster, own in the slots | 128 | 0.00 | −68 | −11 |

  With |η|: IL3 own at |η| 1.2-1.6 (−0.26 µm core); ID4 with another particle's cluster at |η| 2.0-2.4 (−90 µm 95 %);
  ID3 the same at |η| 1.6-2.0 (−49 µm 95 %).
- **Today's inner skips, against inner "top or second"** (today's +0.2 µm prompt, −281 µm displaced): IL1 with no
  own cluster (−162 µm displaced), IL2 (−46), ID2 (−36), ID1 (−31).
- Validation gives the same order (every skip: IL1 then IL2 with another particle's cluster on top; outer skip: IL3
  first).

**In plain words:**
- most of the prompt gain from skipping is the first barrel layers (IL1, then IL2) at |η| 1.2-2.0 when the ranker's
  top choice is another particle's cluster while the own one is among the slots;
- most of the displaced gain is IL1 and IL2 on tracks produced beyond them;
- the outer skip adds IL3 (|η| 0.8-2.0; half of it on own clusters at the barrel end) for the prompt core, and ID4 and
  ID3 in the forward region (|η| 1.6-2.4, another particle's cluster on top) for the tails.

### Mechanism of the outer skip and the drag check [M]

**Outer skip kept** (27-fit form; combined test): prompt 2.2 % of tracks, b/c daughters 4.1 %, displaced not b/c
7.9 % (beyond 5 cm 11.0 %).
- The skipped outer cluster was the track's own in 40 % (prompt), 32 % (b/c) and 11 % (displaced not b/c). For the
  top outer choices on the pair as a whole the shares are 97.8 %, 96.2 % and 70.4 %.
- The step-1-rerun form skips more often (prompt 2.6 %, displaced not b/c 11.7 %) and more own clusters (44 % of the
  prompt skips).

**Fixes and breaks against today** (27-fit form; tracks whose estimate differs, a fix is closer to the truth;
contributions to today's width):

| column | differ | fixes / breaks | core: all / fixes / breaks | 95 %: all / fixes / breaks | an own outer cluster skipped: tracks, core, 95 % | only not-own outer clusters skipped: the same |
|---|---|---|---|---|---|---|
| prompt z0 | 907 of 40,936 | 713 / 194 | −1.55 / −1.73 / +0.22 | −381 / −391 / +23 | 359, −0.68, −73 | 548, −1.00, −337 |
| b/c d0 | 59 of 1,454 | 49 / 10 | −0.71 / −0.75 / −0.03 | −187 / −195 / +38 | 19, −0.31, −2 | 40, −0.55, −123 |
| displaced d0 | 333 of 4,780 | 223 / 110 | −47 / −69 / +22 | −274 / −344 / +185 | 48, −3, −42 | 285, −43, −254 |

- Only tracks with an outer skip differ from today: when no outer skip is kept, the inner choice is today's.
- With inner "top or skip" (16) instead, 5,670 prompt tracks differ, 2,885 fixes against 2,785 breaks. The inner
  side then loses the second choice (+1.54 µm core on the tracks with no outer skip).

**The drag check** (combined test):

| form | prompt tracks with an outer second kept | own share: kept outer second / today's top there | inner own kept: this form / today | inner top candidate own: this form's step 1 / today's |
|---|---|---|---|---|
| outer top or second with step 1 rerun × inner top, second or skip | 5,206 (12.7 %) | 87.0 / 88.1 % | 84.7 / 87.8 % | 85.9 / 91.3 % |
| outer top or second in the final fit only × inner top, second or skip | 4,569 (11.2 %) | 96.5 / 88.6 % | 91.6 / 89.0 % | (today's candidates) |

- With step 1 rerun, the χ² picks a second outer cluster no better than the top. The moved step-1 track then finds
  worse inner candidates, and those tracks add +0.52 µm and +175 µm to today's prompt z0 widths.
- With the inner candidates fixed, the same option picks own seconds and gains (−1.38 µm, −323 µm).
- The section below said the second-choice outer cluster was "wrong but self-consistent". The outer second is not
  mostly wrong; the inner candidates are what the move spoils.

### Coefficient tables [M counts, E memory]

| pairing | tracks whose kept fit uses a model-computed set | pattern classes | sets addressed, one memory per class (model-computed) | sets as one memory (model-computed), Mbit | UltraRAM per pair of pipelines [E] |
|---|---|---|---|---|---|
| today | 20.7 % | 4 | 11,162 (10,046) | 6,830 (5,915), 6.1 | 143 (110 carried in the budget) |
| outer top or skip, never both, final fit only × inner top, second or skip | 21.2 % | 12 | 24,300 (22,544) | 8,137 (7,222), 7.3 | 299 |
| outer top or skip, final fit only × inner top, second or skip | 21.2 % | 16 | 27,249 (25,337) | 8,237 (7,322), 7.3 | 352 |
| outer top or skip, final fit only × inner top or skip | 21.6 % | 16 | 26,968 (25,056) | 8,194 (7,279), 7.3 | 352 |

- Sets addressed on validation and test together: a lower bound for what hardware must hold.
- Memory: 10 k fit and k (2 k + 1) χ² numbers of 18 bits per set; UltraRAM = 72-bit words of the largest set of
  the class × 4,096-deep blocks.
- Per outer-skip combination, 59-94 % of the tracks sit on model-computed sets (33 % when both inner surfaces are
  skipped too); today's inner skips 72-88 %; today's top choice 20.1 % (test).
- The recount puts today's coefficient UltraRAM at 143, above the 110 carried in the budget (the budget already said
  110 "may be low"). It never binds: 299 per pair of pipelines is 12 % of a VP1802 and 23 % of a VU13P.

### Cost [E] and units per board [E]

**DSPs, per pipeline, final fits and χ²** (largest pattern k = 8; one coefficient set and one χ² per surface
pattern, shared within a pattern as for inner "top, second or skip"):
- outer pattern with s outer surfaces left out: k = 8 − s, fits 40 k, χ² 4 n_o² + 12 n_o + 72 with n_o = 2 (k − 2);
- one combination per pattern (inner "top or skip"): 10 k + (2 k)² + 2 k per pattern.

| pairing | final fits | surface patterns | final fits and χ², per pipeline | DSPs per unit (with step 1 and projection) | added per unit | fit-logic LUTs per unit | final-choice levels | clocks at 360 MHz |
|---|---|---|---|---|---|---|---|---|
| today | 9 | 4 | 1,112 (1,110 carried) | 2,344 | — | 10k | 4 | 33-41 |
| outer top or skip, never both, final fit only × inner top, second or skip | 27 | 12 | 2,856 | 5,832 | +3,488 | 30k | 5 | 34-42 |
| outer top or skip, final fit only × inner top, second or skip | 36 | 16 | 3,520 | 7,160 | +4,816 | 40k | 6 | 35-43 |
| outer top or skip, final fit only × inner top or skip | 16 | 16 | 3,520 | 7,160 | +4,816 | 18k | 4 | 32-40 (no second-best selection) |

- The fit-logic LUTs scale today's 10k with the number of fits (rough).
- The step-1-rerun forms, from the section below: 9,360 DSPs and 1,064k LUTs (36), 8,400 and 1,056k (16), with 4
  step-2 instances and 4 store read copies.
- The 16-fit forms are not cheaper than the 36 in DSPs on this count. The 16 patterns each need their own set and χ²
  whether they hold one combination or four.

**Units per board** (the consolidated budget's recommended unit: VP1802 745-887k LUTs, 3,361-3,733 DSPs; 3 units on
4 interleaved pipelines 48-61 % LUTs, 47-53 % DSPs; VU13P 1 unit, 2 on 3 pipelines at the lower estimates; LUTs to
70 %, DSPs to 100 %; the added DSPs are per pipeline):

| device | pairing | 3 units on 4 pipelines | 2 units on 3 pipelines | 1 unit | units per board | boards (162 units) |
|---|---|---|---|---|---|---|
| VP1802 | today | DSPs 47-53 %, LUTs 48-61 % | | | 3 | 54 |
| VP1802 | outer top or skip, never both, final fit only × inner top, second or skip | DSPs 96-102 % | DSPs 72-76 %, LUTs 36-45 % | | **2; 3 at the lower estimate** | **81 (54)** |
| VP1802 | the 36- and 16-fit final-fit-only forms | DSPs 114-120 %: no | DSPs 86-90 % | | 2 | 81 |
| VU13P | today | | DSPs 49-52 %, LUTs 69-85 % | DSPs 32-34 %, LUTs 43-51 % | 1 (2 at the lower estimates) | 162 (81) |
| VU13P | outer top or skip, never both, final fit only × inner top, second or skip | | DSPs 92-95 %, LUTs 71-87 % (just over the 70 % guide at the lower estimate) | DSPs 61-62 %, LUTs 44-53 % | 1 (2 only marginally at the lower estimates) | 162 |
| VU13P | the 36- and 16-fit final-fit-only forms | | DSPs 108-111 %: no | DSPs 72-73 % | 1 | 162 |
| both | the step-1-rerun forms | | | | VP1802 1, VU13P 0 | 162 / — |

- The interleaved 2-unit DSP figures come from splitting the budget's ranges into a per-unit part (23-141 DSPs) and a
  per-pipeline-pair part (3,338-3,592). That is an estimate from rounded percentages.

### Choices for the physicist (each with the alternative)

1. **Adopt outer "top or skip, never both" in the final fit only × inner "top, second or skip" as the baseline.**
   - The alternative is to keep today's.
   - What it trades: on the VP1802 3 units per board need about 230 DSPs more than the device has (upper estimate).
2. **How to close the VP1802 DSP margin.**
   - Build part of the χ² multiplications in LUTs.
   - A cheaper arithmetic for leaving one surface out of a full fit (an update from the full fit's residual with
     per-pattern coefficients). It must be checked against the separate-pattern fit on the fixed tables.
   - Accept 2 units per VP1802 (81 boards).
   - None of these is estimated carefully. The cheaper arithmetic is close to what the parallel agent studies
     (closed-form leave-one-out from the full fit).
3. **A next study, cheap in DSPs, needing its own declaration:** outer "top, second or skip, never both" in the final
   fit only.
   - The diagnostic outer "top or second" in the final fit only gains −1.4 µm prompt z0 by itself.
   - On ID3 and ID4 the skipped top choice is mostly another particle's cluster with the own cluster in the slots.
   - A second candidate does not add a surface pattern, so it costs little beyond the 27-fit form (like inner "top or
     second": about 270 more multiplications per pattern, not counted here).
4. **The barrel-end anomaly (IL3 at |η| 1.6-2.0).** Check the measurement error and ladder-bit radius there before
   tuning anything on it. The CNN angles are placeholders, and a cluster-length-dependent z error may be part of it.
5. **The 16-fit pairings** are reported as asked. Neither form is recommended: the final-fit-only one gains only the
   95 % width, at the 36's DSPs.

### Deviations from the plan

- **Minor, documented:**
  - **The physicist's additions arrived after the second addendum's numbers.** The 16-fit pairing was already declared
    and is reported as declared; it was made primary by the third addendum, which says so.
  - **`variant` was refactored** into `gather`, `inner_sources` and `merged`, shared with `finalskip` and `dropfits`.
    The rebuilt outer-00 fits equal the stored ones exactly (0.0 µm on every track), and the stored per-combination
    files were not rewritten.
  - **The first `dropped` outputs (10:20 CST) were deleted and redone at 10:24,** with a truth view by |η| added and
    the group labels fixed for tables. The numbers did not change.
  - **The units-per-board split** of the budget's ranges is my estimate.
- **Material: none.** Nothing was retrained or rebuilt, and no test number entered a choice. The options, pair, skip
  count, price and rule are as declared.

### Resources [M]

- 10 guarded jobs on the shared lane (`lane_run.sh`), none killed:
  - `finalskip`: 186 s and 0.98 GB on validation, 244 s and 1.33 GB on test;
  - `fscells`: 15-16 s;
  - `dropfits`: 133-162 s, up to 1.09 GB;
  - `dropped` and the reports: seconds.
  3 threads.
- WDMac 9.5 GB free at the end (the floor is 5 GB); internal disk about 22 GB free.

### Files

- Code (`scratch_local/direct_regression_bdt/`): `combi.py` (`finalskip`, `fscells`, `fsreport`, `dropfits`,
  `dropped`, `dropreport`), `run_finalskip.sh`, `run_dropped.sh`.
- WDMac `eval/`:
  - `cmb_AAAA_OT_BRGBL_{val,test}_finalskip.npz` (keys `o<ab>_<pXY>_{d,chi2,nc,nsk,O,used,model}`, `o<ab>_nsk_o`; ab in
    00 02 20 22 01 10 11);
  - `..._finalskip_tables_{val,test}.json`, `..._finalskip_cells_{val,test}.json`,
    `..._finalskip_secondary_picks.json`, `..._finalskip_report.md`;
  - `..._{val,test}_dropfits.npz`, `..._dropped_{val,test}.json`, `..._dropped_report.md`.
- The per-combination files of the section below (`..._{val,test}_o<ab>.npz`) are unchanged; the parallel agent reads
  them.

## Outer × inner combinatorics, and what the inner "top, second or skip" option catches (2026-11-25, 07:13-08:14 CST; the "top or skip" option and the plain names added 09:20-10:00 CST)

The physicist's questions (2026-11-25):
- "What is the 3x3 catching that the 2x2 and displaced 2x2 is missing? Also, how much loss are we taking from using the
  top-best in the outer layer pairs, for both prompt and displaced? Please study these by considering more of the
  combinatorics, including (3x3, 2x2, top-only) x (3x3, 2x2, top-only) also in the outer-2 layers. Please fill in the
  entire matrix of options for those and the same set on inner-2 layers, so we can have a good picture."
- (09:20) "The 2x2 is 2nd best inclusive, right? So what we did not study is just top candidate vs skip in each layer
  (a different 2x2 matrix... these 2x2 and 3x3 handles were not good names, yet again)".

**Names.** Each option is named by what each of the two surfaces of a pair may take, with its number of combinations:

| option | combinations |
|---|---|
| "top" | 1 |
| "top or second" | 4 |
| "top or skip" | 4 |
| "top, second or skip" | 9 |
| "top or second, plus the displaced ranker's top" | 5 |
| "top or second, plus the displaced ranker's top or second" | 8 |
| "true own clusters" | the ceiling |

- The naming key at the top of this file maps the old handles.
- A pairing is "outer option × inner option".
- **Today's pairing:** outer "top" × inner "top, second or skip" (9), the reported chain at price 100.

**Setup.**
- **Plan:** written before any number (`COMBINATORICS_PLAN.md`), with an addendum for the "top or skip" option and the
  names written before any of its numbers. Frozen copies: `logs/COMBINATORICS_PLAN_as_declared_2026-11-25_0716.md`
  and `logs/COMBINATORICS_PLAN_with_addendum_2026-11-25_0922.md` on WDMac.
- **Configuration:** scenario AAAA, input tracks `_OT`, output tracks `_BRGBL`. Prompt rankers 50 trees × depth 3;
  displaced inner ranker 20 trees × depth 3 (seed 1). Nothing retrained.
- **Files:** test TTbar 9, 10 + H→ττ 5; validation TTbar 8 + H→ττ 4 for the secondary price only. TTbar 4, 6 and
  H→ττ 7, 8 never read.
- **Code and outputs:** `combi.py` (next to `dranker.py`), `lane_run.sh`, `run_combi.sh`; numbers in
  `eval/cmb_AAAA_OT_BRGBL_*` and `logs/cmb_AAAA_OT_BRGBL_*` on WDMac. The first version of the matrix, without "top or
  skip", is kept as `..._cells_{val,test}_v1.json`, `..._report_v1.md`.
- All results [M] unless marked.

### A correction to the two previous sections (found in this study)

- **What happened:** `partb.load2` chooses its files through a module setting (`partb.SUF`) that only
  `pricecond.choice` set to the broken-line chain ("_g"); `dranker.py` never set it. So **the displaced ranker of the
  two 2026-11-24 studies was trained on, and drew its candidates from, the regression-fitted step-1 chain's candidate
  tables** (`cand2_<ranker>_*`, `step1_<ranker>_*`), not the reported broken-line chain's (`..._g_*`). Its window
  centre, step-1 class and step-1 inputs came from the other step-1 fit. The prompt side of both studies used the
  right files.
- **Fixed** in `dranker.py` and `combi.py` (`partb.SUF = SUF` at import).
- **Its effect, measured** on the same tracks (combined test; prompt 50 trees × depth 3, displaced 20 trees × depth 3;
  the same forests, now on the broken-line chain's candidates). Core b/c-daughter d0 / prompt z0 (95 %) / displaced
  d0, µm:

  | inner option (outer top) | as reported | displaced candidates from the broken-line chain |
  |---|---|---|
  | top or second, plus the displaced ranker's top (5; t_d 0.3, P_d 100) | 22.3 / 92.0 (1155) / 560 | 22.4 / 92.0 (1163) / 557 |
  | top or second, plus the displaced ranker's top or second (8) | 22.2 / 92.1 (1142) / 558 | 22.4 / 92.1 (1160) / 557 |
  | top, plus the displaced ranker's top (2; t_d 0.3, P_d 30) | 23.6 / 94.9 (1568) / 543 | 23.7 / 95.0 (1649) / 537 |

  The changes are within the errors except the third option's 95 % width (+81 µm). **The earlier verdicts stand.**
- **Not redone:**
  - retraining the forests on the broken-line chain's candidates (a choice below);
  - inner "top, second or skip, plus the displaced ranker's top" (10), whose pick used t_d 0.2;
  - the other ranker pairings.

### Answer first

1. **Skipping on the outer pair is what the matrix lacked, and it is a large gain.** Outer "top or skip" (4) × inner
   "top, second or skip" (9) beats today's pairing beyond 2 paired errors on all five columns (combined test):

   | column | change against today, µm | today → this pairing, µm |
   |---|---|---|
   | prompt z0 core | −2.5 ± 0.3 | 92.1 → 89.7 |
   | prompt z0 95 % width | −370 ± 57 | 1,194 → 825 |
   | b/c-daughter d0 | −1.1 ± 0.5 | |
   | prompt d0 | −0.7 ± 0.1 | |
   | displaced d0 | −55 ± 20 | 554 → 499 |

   - The gain holds in each sample and on validation: prompt z0 −2.4 ± 0.3 µm (TTbar), −2.5 ± 0.6 (H→ττ), −2.3 ± 0.35
     (validation).
   - It recovers most of the loss to perfect outer clusters: the true-own-cluster outer ceiling, with the same inner
     option, is at 88.8 µm prompt z0.
   - Outer "top or skip" × inner "top or second, plus the displaced ranker's top" (5) is nearly as good (prompt z0
     −2.2, 95 % −363, displaced −52).
2. **The cost is the step-2 hardware, 4 times over [E].** Each outer combination is its own step-1 fit, projection,
   fetch and step-2 ranking. For outer "top or skip" × inner "top, second or skip" that is about 9,360 DSPs and 1.06M
   LUTs per unit, against 2,340 and 266k for today on the same basis, plus 4 read copies of the cluster store. That is
   1 unit per VP1802 instead of 3, and none on a VU13P.
   - **Not studied, and the obvious next step:** a cheaper form that skips an outer cluster in the final fit only,
     keeping today's inner candidates (no extra forests, fetch or store copies; only more final fits).
3. **Why skipping helps on the outer pair while the second does not:**
   - outer "top or second" makes everything worse (95 % width +175 µm with the inner "top, second or skip");
   - outer "top, second or skip" sits in between (prompt z0 −0.8 ± 0.4);
   - outer "top or skip" can only remove a cluster, so a wrong outer top choice is dropped when the fit is better
     without it. A second-choice outer cluster instead moves the step-1 track, the inner candidates are rebuilt
     around it, and a wrong but self-consistent outer and inner set can win on χ².
   This is a mechanism reading; it is consistent with the own-cluster fractions but was not checked track by track.
   (Checked at 10:10 CST in the section above: the moved step-1 track does spoil the inner candidates, but the kept
   outer second is as often own as the top. It is not "wrong", as written here.)
4. **Inner "top or skip" (4) instead of inner "top, second or skip" (9), with outer "top":**
   - it keeps 97 % of the larger option's displaced d0 gain over inner "top" (563 against 554 µm) and 98 % of its
     95 % width gain (1,205 against 1,194);
   - it keeps only 42 % of the prompt z0 core gain (93.6 against 92.1 µm: +1.5 ± 0.4 against today), 41 % of the
     b/c-daughter d0 gain and 22 % of the prompt d0 gain;
   - the DSP saving is small, about 240 per unit (2,100 against 2,340 [E]), because both use the same four surface
     patterns.
   The second-best cluster is what carries the prompt core; skipping is what carries the displaced d0 and the tails.
5. **What inner "top, second or skip" catches that inner "top or second" misses** (Part 1): only its skip choices.
   - On 21.6 % of displaced, non-b/c tracks it skips (27.9 % beyond 5 cm); 85 % of those surfaces hold no own cluster.
     That is its −281 µm of displaced d0.
   - It also skips on 3.9 % of prompt tracks, and there 46 % of the skipped clusters were the own cluster ranked
     first. That is why its prompt z0 95 % width is larger than the "top or second" options' (net +42 µm).
   - Against the two displaced-ranker options it catches nothing robust: b/c d0 −0.5 µm on test, the sign reversed on
     validation.
6. **The loss from the outer top choice** (inner "top, second or skip"; combined test):
   - **against the true-own-cluster ceiling:** prompt z0 +3.3 ± 0.4 µm, 95 % +509 µm, prompt d0 +1.0, b/c d0 +1.6,
     displaced d0 +191 ± 34 µm;
   - **against outer "top or skip":** +2.5 ± 0.3, +370, +0.7, +1.1, +55 ± 20. Outer "top or skip" recovers 76 % of the
     prompt z0 core loss, 73 % of the 95 % width loss and 29 % of the displaced d0 loss;
   - **against outer "top or second":** −0.5 (outer top is better);
   - **against outer "top, second or skip":** +0.8.
7. **The declared rule and the recommendation.**
   - Seven pairings pass the rule, among 115 tests:
     - the four outer "top or skip" pairings with inner "top or skip", "top, second or skip" and the two
       displaced-ranker options;
     - the three outer "top, second or skip" pairings already found (prompt d0 or prompt z0 at the 2-error edge).
   - The outer "top or skip" passes are far beyond the edge (up to 8 paired errors).
   - Costs compared after that, the measured form needs 4 times the step-2 hardware.
   - **Recommendation:**
     - keep today's pairing as the buildable baseline;
     - make the outer skip the next study, in its cheap form (outer skip in the final fit only, today's inner
       candidates). It needs its own pre-declaration and new fits (about 15 minutes of jobs).
     - If most of the 2.5 µm survives in that form, it would replace today's pairing.

### Part 1. What inner "top, second or skip" catches (outer "top"; test, combined; diagnosis, no choice made)

Today's pairing (inner "top, second or skip" (9), price 100) against three other inner options, all with outer "top":
- inner "top or second" (4);
- inner "top or second, plus the displaced ranker's top" (5);
- inner "top or second, plus the displaced ranker's top or second" (8).

The two displaced-ranker options are at t_d 0.3, P_d 100, with the displaced side on the broken-line chain's candidates
(see the correction above). Truth is used for evaluation only.

**Tracks on which the kept combination differs from today's** (test; validation in brackets):

| class | tracks | against inner "top or second" | against inner "top or second, plus the displaced ranker's top" | against inner "top or second, plus the displaced ranker's top or second" |
|---|---|---|---|---|
| prompt | 40,936 | 1,609 (3.9 %) [3.9 %] | 2,800 (6.8 %) [6.9 %] | 3,148 (7.7 %) [7.6 %] |
| b/c daughters | 1,454 | 94 (6.5 %) [5.6 %] | 104 (7.2 %) [8.2 %] | 114 (7.8 %) [9.0 %] |
| displaced, not b/c | 3,573 | 773 (21.6 %) [21.2 %] | 462 (12.9 %) [13.7 %] | 465 (13.0 %) [13.8 %] |
| — production radius 1-5 mm | 374 | 11 (2.9 %) | 20 (5.3 %) | 23 (6.1 %) |
| — 5-20 mm | 287 | 20 (7.0 %) | 28 (9.8 %) | 31 (10.8 %) |
| — 2-5 cm | 699 | 124 (17.7 %) | 85 (12.2 %) | 80 (11.4 %) |
| — beyond 5 cm | 2,213 | 618 (27.9 %) | 329 (14.9 %) | 331 (15.0 %) |

**What today's option kept on those tracks:**
- Against inner "top or second" it always kept a combination that skips a surface (it contains every "top or second"
  combination and differs only by skipping). Counted by what it kept on the two surfaces (top / skip, second / skip,
  skip / top, skip / second, skip / skip):
  - prompt tracks: 357, 160, 650, 61, 381;
  - displaced, non-b/c tracks: 117, 75, 412, 48, 121.
- Against inner "top or second, plus the displaced ranker's top", on prompt tracks it kept:
  - the top for 1,413 (the displaced ranker's top won there in the other option);
  - a second for 292;
  - a skip for 1,095.
- Against the same option, on displaced (non-b/c) tracks it kept a skip for 410 of 462.

**Truth on the surfaces today's option skipped** (against inner "top or second"; own-cluster rank by the prompt
ranker's score):

| class (surfaces skipped) | own 1st | own 2nd | own 3rd or lower | own in the window, not in a slot | own outside the window | no own cluster |
|---|---|---|---|---|---|---|
| prompt (1,990) | 909 (46 %) | 220 (11 %) | 196 (10 %) | 209 (11 %) | 260 (13 %) | 196 (10 %) |
| b/c daughters (118) | 42 | 14 | 16 | 9 | 11 | 26 |
| displaced, not b/c (894) | 61 (7 %) | 13 | 13 | 6 | 38 | 763 (85 %) |

Where it used a second (prompt, 221 surfaces): own 1st 101, own 2nd 40, own 3rd or lower 19, in the window not in a
slot 31, outside the window 28, no own cluster 2.

**Fixes and breaks.** Among the differing tracks, "fixes" are those whose residual today's option makes smaller and
"breaks" those it makes larger (prompt z0 for prompt tracks, d0 otherwise). Each group's contribution is the other
option's width recomputed with that group's estimates swapped to today's. µm:

| inner option compared (outer "top") | column | differing (fixes / breaks) | today minus the other: core | from fixes / breaks | 95 % width | from fixes / breaks |
|---|---|---|---|---|---|---|
| top or second | prompt z0 | 1,609 (761 / 848) | +0.22 | −1.54 / +1.84 | +42 | −324 / +683 |
| top or second | b/c d0 | 94 (54 / 40) | −0.78 | −1.18 / +0.73 | | |
| top or second | displaced d0 | 858 (552 / 306) | −281 | −344 / +81 | | |
| top or second | displaced not b/c d0 | 773 (501 / 272) | −329 | −482 / +147 | | |
| top or second, plus the displaced ranker's top | prompt z0 | 2,800 (1,409 / 1,391) | +0.12 | −1.49 / +1.58 | +31 | −212 / +335 |
| top or second, plus the displaced ranker's top | b/c d0 | 104 (54 / 50) | −0.55 | −1.01 / +0.45 | | |
| top or second, plus the displaced ranker's top | displaced d0 | 551 (267 / 284) | −2.6 | −52 / +69 | | |
| top or second, plus the displaced ranker's top | displaced not b/c d0 | 462 (218 / 244) | +48 | −76 / +141 | | |
| top or second, plus the displaced ranker's top or second | prompt z0 | 3,148 (1,595 / 1,553) | +0.02 | −1.59 / +1.56 | +34 | −219 / +355 |
| top or second, plus the displaced ranker's top or second | b/c d0 | 114 (56 / 58) | −0.52 | −1.03 / +0.38 | | |
| top or second, plus the displaced ranker's top or second | displaced not b/c d0 | 465 (213 / 252) | +41 | −83 / +143 | | |

**Why today's prompt z0 95 % width is larger than the other three options'** (1,194 against 1,153, 1,163 and
1,160 µm, test):
- **The cause:** its skip choices on prompt tracks. Against inner "top or second, plus the displaced ranker's top",
  split by what today's option kept, the excess is +48 µm from the tracks where it skipped (1,095), −4 µm where it kept
  the top and −6 µm where it kept a second. Against the last option: +49 / −3 / −5.
- **The mechanism:**
  - a fit without its innermost inner cluster has a much wider z0 error;
  - today's skip is taken on the χ² alone, so it also drops correct clusters (46 % of its prompt skips were the own
    cluster ranked first);
  - the displaced-ranker options skip only through the displaced candidate, whose ranker scores own clusters high.
- **Caution:** on validation today's 95 % width is the narrower one (−83 µm). The test difference (+31 ± 38 µm) is
  within its error.

### Part 2. What was built

- **Rows, the outer option.** The pair is the two innermost outer surfaces where the step-1 top choice is above 0.1
  (order IL3, IL4, ID3, ID4). On each, the step-1 ranker's top or second (whatever its score), or a skip:
  - "top";
  - "top or second" (4);
  - "top or skip" (4);
  - "top, second or skip" (9);
  - "true own clusters": the own cluster in the step-1 outer slots on every outer surface, else empty.
  Tracks with one surface in the pair get the options on that surface only; tracks with none get only "top".
- **For each outer combination:**
  - step 1 refitted (the broken-line step-1 table);
  - inner candidates rebuilt from the nano clusters exactly as `partb.cands` does (the same narrowed-window table by
    step-1 class, centred on the new step-1 track; slots 8 / 4 / 8 / 4);
  - scored with the prompt step-2 ranker and the displaced ranker as trained;
  - 14 inner fits: the 9 of inner "top, second or skip" (which hold the "top", "top or second" and "top or skip"
    combinations), the true own clusters (own cluster among the slots), the displaced ranker's top and its 3 other
    "top or second" combinations (t_d 0.3).
- **"Top or skip" is a re-selection.** Outer combinations 00, 02, 20, 22 and inner fits p00, p02, p20, p22 of the
  stored files; no new fit.
- **Pick per pairing:** over all its outer × inner combinations (81 for outer and inner "top, second or skip"), the
  lowest χ² + 100 × (surfaces skipped by choice).
  - A skip by choice is a surface where that side's top choice (score ≥ 0.1) has a cluster and the combination leaves
    it empty.
  - A surface already empty because its top score is below 0.1 is not counted; that threshold stays inside every
    option.
  - True-own-cluster sides carry no price.
- **Checks [M]:**
  - the rebuilt candidates equal the stored broken-line candidates for the "top" step 1 on every validation and test
    file (slot lists, window counts and crossings 100 % identical);
  - the refitted "top" step 1 equals the stored one (largest difference 0.0);
  - the nine combinations of inner top, second or skip equal the stored ones (test: every track; validation: all but 1 of 27,269);
  - today's pairing therefore equals the reported chain (combined test 21.9 / 92.1 (1194) / 554 µm).
- **Run time [M]:**
  - 20 combination jobs (10 outer combinations × 2 sets), 47-132 s each, peaks 0.85-1.30 GB;
  - pairing evaluation 45-85 s per set;
  - about 40 minutes of jobs for the first version, and 3 minutes for the "top or skip" re-selection.

### The matrix, combined test [M]

**prompt z0 core, combined test: value, and change against today's pairing (outer top × inner top, second or skip) ± paired error, µm**

| outer option \ inner option | top (1) | top or second (4) | top or skip (4) | top, second or skip (9) | true own clusters | top or second, plus the displaced ranker's top (5) | top or second, plus the displaced ranker's top or second (8) |
|---|---|---|---|---|---|---|---|
| top (1) | 94.7 (+2.5 ± 0.4) | 91.9 (-0.2 ± 0.2) | 93.6 (+1.5 ± 0.4) | **92.1** (today) | 89.5 (-2.6 ± 0.4) | 92.0 (-0.1 ± 0.2) | 92.1 (-0.0 ± 0.2) |
| top or second (4) | 95.1 (+3.0 ± 0.5) | 92.4 (+0.3 ± 0.3) | 94.3 (+2.2 ± 0.5) | 92.7 (+0.5 ± 0.3) | 90.8 (-1.3 ± 0.5) | 92.6 (+0.5 ± 0.3) | 92.7 (+0.6 ± 0.3) |
| top or skip (4) | 92.5 (+0.3 ± 0.5) | 89.9 (-2.3 ± 0.3) | 91.4 (-0.7 ± 0.4) | 89.7 (-2.5 ± 0.3) | 87.7 (-4.5 ± 0.4) | 90.0 (-2.2 ± 0.3) | 90.1 (-2.0 ± 0.3) |
| top, second or skip (9) | 94.2 (+2.1 ± 0.5) | 91.6 (-0.6 ± 0.4) | 93.1 (+0.9 ± 0.5) | 91.3 (-0.8 ± 0.4) | 90.4 (-1.7 ± 0.5) | 91.7 (-0.5 ± 0.4) | 91.7 (-0.4 ± 0.4) |
| true own clusters | 91.5 (-0.6 ± 0.5) | 88.7 (-3.5 ± 0.4) | 90.5 (-1.6 ± 0.4) | 88.8 (-3.3 ± 0.4) | 86.7 (-5.5 ± 0.5) | 88.7 (-3.4 ± 0.4) | 88.9 (-3.3 ± 0.4) |

**prompt z0 95 % width, combined test: value, and change against today's pairing (outer top × inner top, second or skip) ± paired error, µm**

| outer option \ inner option | top (1) | top or second (4) | top or skip (4) | top, second or skip (9) | true own clusters | top or second, plus the displaced ranker's top (5) | top or second, plus the displaced ranker's top or second (8) |
|---|---|---|---|---|---|---|---|
| top (1) | 1675 (+480 ± 83) | 1153 (-42 ± 46) | 1205 (+11 ± 28) | **1194** (today) | 736 (-458 ± 68) | 1163 (-31 ± 38) | 1160 (-34 ± 37) |
| top or second (4) | 1961 (+767 ± 135) | 1409 (+215 ± 94) | 1407 (+213 ± 80) | 1369 (+175 ± 81) | 945 (-249 ± 66) | 1389 (+195 ± 92) | 1382 (+188 ± 92) |
| top or skip (4) | 1137 (-57 ± 65) | 862 (-332 ± 60) | 840 (-354 ± 58) | 825 (-370 ± 57) | 646 (-548 ± 71) | 831 (-363 ± 62) | 827 (-367 ± 61) |
| top, second or skip (9) | 1769 (+574 ± 138) | 1251 (+57 ± 82) | 1158 (-36 ± 71) | 1100 (-94 ± 66) | 919 (-275 ± 67) | 1142 (-52 ± 73) | 1122 (-72 ± 71) |
| true own clusters | 882 (-313 ± 69) | 697 (-497 ± 73) | 707 (-487 ± 70) | 685 (-509 ± 71) | 572 (-622 ± 76) | 680 (-514 ± 73) | 680 (-514 ± 73) |

**b/c-daughter d0 core, combined test: value, and change against today's pairing (outer top × inner top, second or skip) ± paired error, µm**

| outer option \ inner option | top (1) | top or second (4) | top or skip (4) | top, second or skip (9) | true own clusters | top or second, plus the displaced ranker's top (5) | top or second, plus the displaced ranker's top or second (8) |
|---|---|---|---|---|---|---|---|
| top (1) | 23.6 (+1.8 ± 0.7) | 22.6 (+0.8 ± 0.5) | 22.9 (+1.0 ± 0.4) | **21.9** (today) | 20.8 (-1.0 ± 0.5) | 22.4 (+0.6 ± 0.5) | 22.4 (+0.5 ± 0.5) |
| top or second (4) | 23.5 (+1.6 ± 0.9) | 22.3 (+0.5 ± 0.6) | 22.4 (+0.5 ± 0.6) | 21.4 (-0.5 ± 0.5) | 20.5 (-1.3 ± 0.6) | 21.9 (+0.0 ± 0.5) | 21.8 (-0.1 ± 0.5) |
| top or skip (4) | 22.5 (+0.7 ± 0.6) | 21.1 (-0.7 ± 0.5) | 21.4 (-0.4 ± 0.5) | 20.8 (-1.1 ± 0.5) | 19.8 (-2.0 ± 0.6) | 21.2 (-0.7 ± 0.5) | 21.1 (-0.8 ± 0.5) |
| top, second or skip (9) | 23.0 (+1.1 ± 0.8) | 21.8 (-0.0 ± 0.6) | 21.9 (+0.1 ± 0.7) | 21.0 (-0.9 ± 0.6) | 20.0 (-1.8 ± 0.6) | 21.5 (-0.3 ± 0.6) | 21.3 (-0.5 ± 0.6) |
| true own clusters | 21.7 (-0.1 ± 0.6) | 21.0 (-0.9 ± 0.6) | 21.0 (-0.9 ± 0.6) | 20.2 (-1.6 ± 0.5) | 19.5 (-2.3 ± 0.7) | 20.8 (-1.0 ± 0.6) | 20.7 (-1.1 ± 0.6) |

**prompt d0 core, combined test: value, and change against today's pairing (outer top × inner top, second or skip) ± paired error, µm**

| outer option \ inner option | top (1) | top or second (4) | top or skip (4) | top, second or skip (9) | true own clusters | top or second, plus the displaced ranker's top (5) | top or second, plus the displaced ranker's top or second (8) |
|---|---|---|---|---|---|---|---|
| top (1) | 39.0 (+0.8 ± 0.1) | 38.1 (-0.1 ± 0.1) | 38.9 (+0.7 ± 0.1) | **38.2** (today) | 37.5 (-0.7 ± 0.1) | 38.1 (-0.1 ± 0.1) | 38.2 (-0.0 ± 0.1) |
| top or second (4) | 39.2 (+1.0 ± 0.1) | 38.3 (+0.1 ± 0.1) | 38.9 (+0.8 ± 0.1) | 38.3 (+0.1 ± 0.1) | 38.1 (-0.1 ± 0.1) | 38.3 (+0.1 ± 0.1) | 38.3 (+0.1 ± 0.1) |
| top or skip (4) | 38.4 (+0.2 ± 0.1) | 37.5 (-0.7 ± 0.1) | 38.1 (-0.0 ± 0.1) | 37.5 (-0.7 ± 0.1) | 37.0 (-1.2 ± 0.1) | 37.4 (-0.8 ± 0.1) | 37.5 (-0.7 ± 0.1) |
| top, second or skip (9) | 38.8 (+0.6 ± 0.1) | 37.9 (-0.3 ± 0.1) | 38.5 (+0.3 ± 0.1) | 37.9 (-0.3 ± 0.1) | 37.9 (-0.3 ± 0.1) | 37.9 (-0.3 ± 0.1) | 37.9 (-0.3 ± 0.1) |
| true own clusters | 38.1 (-0.1 ± 0.1) | 37.2 (-1.0 ± 0.1) | 37.7 (-0.5 ± 0.1) | 37.2 (-1.0 ± 0.1) | 36.7 (-1.5 ± 0.1) | 37.1 (-1.1 ± 0.1) | 37.1 (-1.1 ± 0.1) |

**displaced d0 core, combined test: value, and change against today's pairing (outer top × inner top, second or skip) ± paired error, µm**

| outer option \ inner option | top (1) | top or second (4) | top or skip (4) | top, second or skip (9) | true own clusters | top or second, plus the displaced ranker's top (5) | top or second, plus the displaced ranker's top or second (8) |
|---|---|---|---|---|---|---|---|
| top (1) | 866 (+312 ± 39) | 836 (+281 ± 33) | 563 (+9 ± 17) | **554** (today) | 343 (-212 ± 33) | 557 (+3 ± 18) | 557 (+3 ± 18) |
| top or second (4) | 894 (+340 ± 50) | 860 (+305 ± 43) | 590 (+36 ± 27) | 589 (+34 ± 22) | 354 (-201 ± 32) | 601 (+47 ± 26) | 594 (+40 ± 26) |
| top or skip (4) | 755 (+200 ± 38) | 712 (+158 ± 33) | 503 (-51 ± 25) | 499 (-55 ± 20) | 306 (-248 ± 35) | 502 (-52 ± 25) | 505 (-49 ± 25) |
| top, second or skip (9) | 826 (+271 ± 49) | 783 (+229 ± 38) | 560 (+6 ± 30) | 575 (+20 ± 25) | 329 (-226 ± 34) | 587 (+32 ± 28) | 588 (+34 ± 28) |
| true own clusters | 626 (+72 ± 39) | 553 (-1 ± 35) | 371 (-184 ± 36) | 363 (-191 ± 34) | 241 (-314 ± 42) | 352 (-202 ± 35) | 352 (-202 ± 35) |

**displaced, not b/c, d0 core, combined test: value, and change against today's pairing (outer top × inner top, second or skip) ± paired error, µm**

| outer option \ inner option | top (1) | top or second (4) | top or skip (4) | top, second or skip (9) | true own clusters | top or second, plus the displaced ranker's top (5) | top or second, plus the displaced ranker's top or second (8) |
|---|---|---|---|---|---|---|---|
| top (1) | 1899 (+528 ± 69) | 1701 (+329 ± 55) | 1363 (-9 ± 36) | **1372** (today) | 939 (-433 ± 64) | 1324 (-48 ± 37) | 1331 (-41 ± 39) |
| top or second (4) | 1955 (+584 ± 74) | 1822 (+450 ± 63) | 1456 (+85 ± 57) | 1452 (+80 ± 46) | 988 (-384 ± 67) | 1412 (+41 ± 54) | 1420 (+48 ± 55) |
| top or skip (4) | 1681 (+310 ± 64) | 1523 (+151 ± 52) | 1258 (-113 ± 55) | 1230 (-141 ± 43) | 850 (-521 ± 67) | 1207 (-164 ± 51) | 1218 (-154 ± 51) |
| top, second or skip (9) | 1783 (+412 ± 71) | 1636 (+265 ± 59) | 1398 (+27 ± 65) | 1389 (+17 ± 52) | 953 (-419 ± 71) | 1351 (-20 ± 56) | 1358 (-14 ± 57) |
| true own clusters | 1394 (+23 ± 83) | 1217 (-155 ± 74) | 938 (-434 ± 71) | 876 (-496 ± 71) | 534 (-838 ± 78) | 856 (-516 ± 75) | 858 (-513 ± 76) |

### Inner "top or skip" against inner "top, second or skip", outer "top" [M]

**Outer top × inner top or skip, against today's pairing and against inner top** (combined test; µm; the share kept = (inner top − inner top or skip) / (inner top − inner top, second or skip))

| column | inner top | inner top or skip | inner top, second or skip (today) | top or skip minus today | share of today's gain over inner top kept |
|---|---|---|---|---|---|
| prompt z0 core | 94.7 | 93.6 | 92.1 | +1.5 ± 0.4 | 42 % |
| prompt z0 95 % | 1675 | 1205 | 1194 | +11 ± 28 | 98 % |
| prompt d0 core | 39.0 | 38.9 | 38.2 | +0.7 ± 0.1 | 22 % |
| b/c d0 core | 23.6 | 22.9 | 21.9 | +1.0 ± 0.4 | 41 % |
| displaced d0 core | 866 | 563 | 554 | +9 ± 17 | 97 % |
| displaced not b/c d0 core | 1899 | 1363 | 1372 | -9 ± 36 | 102 % |

### All pairings per sample [M]

**All pairings, TTbar test** (core ± error, µm; 1/R in 1e-5 /cm, φ0 in mrad, tan λ in 1e-3; prompt tracks for 1/R, φ0, tan λ)

| outer option \| inner option | b/c d0 | prompt z0 (95 %) | displaced d0 | prompt d0 | displaced not b/c d0 | 1/R | φ0 | tan λ | own kept outer / inner | kept not own outer / inner | χ² tail |
|---|---|---|---|---|---|---|---|---|---|---|---|
| seedlessRefit | 19.8 ± 0.7 | 89.4 ± 1.1 (1502) | 365 ± 49 | 36.3 ± 0.2 | 1127 ± 86 | 8.0 ± 0.1 | 1.2 ± 0.0 | 2.6 ± 0.0 |  | |  |
| top \| top | 23.9 ± 1.4 | 94.1 ± 1.1 (1667) | 800 ± 72 | 39.0 ± 0.3 | 2029 ± 137 | 7.2 ± 0.1 | 1.2 ± 0.0 | 2.7 ± 0.0 | 0.964 / 0.947 | 0.039 / 0.045 | 21.8 % |
| top \| top or second | 22.8 ± 1.2 | 91.6 ± 1.1 (1169) | 780 ± 73 | 38.0 ± 0.3 | 1847 ± 132 | 7.1 ± 0.1 | 1.2 ± 0.0 | 2.7 ± 0.0 | 0.964 / 0.949 | 0.039 / 0.042 | 20.0 % |
| top \| top or skip | 23.1 ± 1.2 | 93.1 ± 1.0 (1216) | 497 ± 52 | 38.7 ± 0.3 | 1494 ± 138 | 6.9 ± 0.1 | 1.2 ± 0.0 | 2.7 ± 0.0 | 0.964 / 0.935 | 0.039 / 0.024 | 18.3 % |
| top \| top, second or skip | 21.9 ± 1.1 | 91.6 ± 1.1 (1217) | 499 ± 54 | 38.1 ± 0.3 | 1490 ± 127 | 6.9 ± 0.1 | 1.2 ± 0.0 | 2.6 ± 0.0 | 0.964 / 0.940 | 0.039 / 0.026 | 17.4 % |
| top \| true own clusters | 20.9 ± 0.9 | 89.1 ± 1.0 (732) | 311 ± 30 | 37.4 ± 0.3 | 1075 ± 130 | 7.0 ± 0.1 | 1.2 ± 0.0 | 2.6 ± 0.0 | 0.964 / 0.965 | 0.039 / 0.000 | 18.7 % |
| top \| top or second, plus the displaced ranker's top | 22.5 ± 1.3 | 91.6 ± 1.0 (1193) | 514 ± 54 | 38.0 ± 0.3 | 1411 ± 124 | 6.9 ± 0.1 | 1.2 ± 0.0 | 2.6 ± 0.0 | 0.964 / 0.941 | 0.039 / 0.024 | 17.6 % |
| top \| top or second, plus the displaced ranker's top or second | 22.5 ± 1.3 | 91.8 ± 1.0 (1203) | 513 ± 54 | 38.1 ± 0.3 | 1414 ± 124 | 6.9 ± 0.1 | 1.2 ± 0.0 | 2.7 ± 0.0 | 0.964 / 0.940 | 0.039 / 0.024 | 17.4 % |
| top or second \| top | 23.6 ± 1.4 | 94.6 ± 1.1 (1950) | 837 ± 80 | 39.1 ± 0.3 | 2084 ± 148 | 7.2 ± 0.1 | 1.3 ± 0.0 | 2.8 ± 0.0 | 0.962 / 0.940 | 0.041 / 0.040 | 20.0 % |
| top or second \| top or second | 22.4 ± 1.2 | 92.1 ± 1.1 (1444) | 800 ± 80 | 38.2 ± 0.3 | 1915 ± 131 | 7.0 ± 0.1 | 1.2 ± 0.0 | 2.7 ± 0.0 | 0.962 / 0.942 | 0.041 / 0.038 | 18.4 % |
| top or second \| top or skip | 22.5 ± 1.1 | 93.8 ± 1.1 (1415) | 532 ± 57 | 38.8 ± 0.3 | 1565 ± 145 | 6.9 ± 0.1 | 1.2 ± 0.0 | 2.7 ± 0.0 | 0.962 / 0.931 | 0.041 / 0.024 | 17.0 % |
| top or second \| top, second or skip | 21.5 ± 1.0 | 92.3 ± 1.1 (1403) | 534 ± 57 | 38.3 ± 0.3 | 1556 ± 128 | 6.9 ± 0.1 | 1.2 ± 0.0 | 2.7 ± 0.0 | 0.962 / 0.935 | 0.041 / 0.026 | 16.2 % |
| top or second \| true own clusters | 20.6 ± 0.9 | 90.2 ± 1.0 (956) | 327 ± 32 | 37.9 ± 0.3 | 1129 ± 123 | 7.0 ± 0.1 | 1.2 ± 0.0 | 2.6 ± 0.0 | 0.961 / 0.950 | 0.042 / 0.000 | 17.0 % |
| top or second \| top or second, plus the displaced ranker's top | 21.9 ± 1.0 | 92.3 ± 1.0 (1435) | 545 ± 59 | 38.2 ± 0.3 | 1521 ± 131 | 6.9 ± 0.1 | 1.2 ± 0.0 | 2.7 ± 0.0 | 0.962 / 0.935 | 0.041 / 0.024 | 16.3 % |
| top or second \| top or second, plus the displaced ranker's top or second | 21.8 ± 1.0 | 92.4 ± 1.0 (1424) | 541 ± 59 | 38.3 ± 0.3 | 1526 ± 133 | 6.9 ± 0.1 | 1.2 ± 0.0 | 2.7 ± 0.0 | 0.962 / 0.935 | 0.041 / 0.024 | 16.1 % |
| top or skip \| top | 22.6 ± 1.3 | 91.9 ± 1.0 (1144) | 682 ± 72 | 38.4 ± 0.3 | 1760 ± 119 | 7.0 ± 0.1 | 1.2 ± 0.0 | 2.7 ± 0.0 | 0.947 / 0.950 | 0.023 / 0.039 | 19.3 % |
| top or skip \| top or second | 21.2 ± 1.1 | 89.4 ± 1.0 (863) | 620 ± 70 | 37.5 ± 0.3 | 1613 ± 115 | 6.9 ± 0.1 | 1.2 ± 0.0 | 2.6 ± 0.0 | 0.949 / 0.952 | 0.023 / 0.037 | 17.4 % |
| top or skip \| top or skip | 21.6 ± 1.1 | 90.7 ± 1.0 (838) | 453 ± 44 | 38.0 ± 0.3 | 1348 ± 128 | 6.8 ± 0.1 | 1.2 ± 0.0 | 2.6 ± 0.0 | 0.954 / 0.943 | 0.025 / 0.026 | 16.3 % |
| top or skip \| top, second or skip | 20.9 ± 0.9 | 89.2 ± 1.0 (823) | 448 ± 45 | 37.5 ± 0.3 | 1318 ± 120 | 6.8 ± 0.1 | 1.2 ± 0.0 | 2.6 ± 0.0 | 0.954 / 0.947 | 0.025 / 0.027 | 15.3 % |
| top or skip \| true own clusters | 19.9 ± 0.8 | 87.2 ± 0.9 (649) | 274 ± 30 | 37.0 ± 0.3 | 942 ± 114 | 6.9 ± 0.1 | 1.2 ± 0.0 | 2.5 ± 0.0 | 0.953 / 0.967 | 0.025 / 0.000 | 16.4 % |
| top or skip \| top or second, plus the displaced ranker's top | 21.2 ± 1.0 | 89.5 ± 1.0 (833) | 448 ± 46 | 37.5 ± 0.3 | 1276 ± 120 | 6.8 ± 0.1 | 1.2 ± 0.0 | 2.6 ± 0.0 | 0.952 / 0.947 | 0.024 / 0.025 | 15.4 % |
| top or skip \| top or second, plus the displaced ranker's top or second | 21.2 ± 1.0 | 89.7 ± 1.0 (830) | 451 ± 45 | 37.5 ± 0.3 | 1285 ± 119 | 6.8 ± 0.1 | 1.2 ± 0.0 | 2.6 ± 0.0 | 0.953 / 0.947 | 0.025 / 0.025 | 15.3 % |
| top, second or skip \| top | 23.2 ± 1.4 | 93.6 ± 1.1 (1774) | 759 ± 75 | 38.8 ± 0.3 | 1863 ± 116 | 7.1 ± 0.1 | 1.2 ± 0.0 | 2.7 ± 0.0 | 0.949 / 0.939 | 0.033 / 0.037 | 18.3 % |
| top, second or skip \| top or second | 21.9 ± 1.1 | 91.2 ± 1.1 (1291) | 702 ± 69 | 37.9 ± 0.3 | 1763 ± 118 | 6.9 ± 0.1 | 1.2 ± 0.0 | 2.6 ± 0.0 | 0.951 / 0.941 | 0.033 / 0.035 | 16.7 % |
| top, second or skip \| top or skip | 22.0 ± 1.1 | 92.5 ± 1.1 (1155) | 502 ± 47 | 38.4 ± 0.3 | 1494 ± 133 | 6.9 ± 0.1 | 1.2 ± 0.0 | 2.7 ± 0.0 | 0.955 / 0.934 | 0.033 / 0.025 | 15.8 % |
| top, second or skip \| top, second or skip | 21.1 ± 1.0 | 90.9 ± 1.1 (1131) | 503 ± 48 | 37.8 ± 0.3 | 1486 ± 124 | 6.8 ± 0.1 | 1.2 ± 0.0 | 2.6 ± 0.0 | 0.955 / 0.938 | 0.033 / 0.026 | 14.9 % |
| top, second or skip \| true own clusters | 20.2 ± 0.8 | 89.6 ± 1.0 (920) | 299 ± 32 | 37.8 ± 0.3 | 1053 ± 112 | 6.9 ± 0.1 | 1.2 ± 0.0 | 2.6 ± 0.0 | 0.953 / 0.949 | 0.036 / 0.000 | 15.8 % |
| top, second or skip \| top or second, plus the displaced ranker's top | 21.7 ± 1.0 | 91.2 ± 1.0 (1172) | 525 ± 50 | 37.8 ± 0.3 | 1443 ± 125 | 6.8 ± 0.1 | 1.2 ± 0.0 | 2.6 ± 0.0 | 0.953 / 0.937 | 0.033 / 0.025 | 15.0 % |
| top, second or skip \| top or second, plus the displaced ranker's top or second | 21.5 ± 1.0 | 91.4 ± 1.0 (1148) | 527 ± 50 | 37.9 ± 0.3 | 1447 ± 124 | 6.8 ± 0.1 | 1.2 ± 0.0 | 2.6 ± 0.0 | 0.954 / 0.937 | 0.033 / 0.025 | 14.8 % |
| true own clusters \| top | 21.9 ± 1.2 | 91.0 ± 1.0 (881) | 550 ± 54 | 38.0 ± 0.3 | 1508 ± 130 | 7.1 ± 0.1 | 1.2 ± 0.0 | 2.6 ± 0.0 | 0.981 / 0.961 | 0.000 / 0.042 | 20.0 % |
| true own clusters \| top or second | 21.0 ± 1.0 | 88.2 ± 1.0 (698) | 524 ± 41 | 37.2 ± 0.3 | 1310 ± 115 | 6.9 ± 0.1 | 1.2 ± 0.0 | 2.6 ± 0.0 | 0.981 / 0.963 | 0.000 / 0.039 | 18.1 % |
| true own clusters \| top or skip | 21.0 ± 1.0 | 89.7 ± 1.0 (697) | 338 ± 33 | 37.6 ± 0.3 | 1023 ± 95 | 6.8 ± 0.1 | 1.2 ± 0.0 | 2.6 ± 0.0 | 0.981 / 0.952 | 0.000 / 0.026 | 16.5 % |
| true own clusters \| top, second or skip | 20.4 ± 0.9 | 88.1 ± 1.0 (677) | 330 ± 33 | 37.2 ± 0.3 | 972 ± 96 | 6.8 ± 0.1 | 1.2 ± 0.0 | 2.5 ± 0.0 | 0.981 / 0.956 | 0.000 / 0.027 | 15.6 % |
| true own clusters \| true own clusters | 19.6 ± 0.7 | 86.2 ± 0.9 (572) | 217 ± 20 | 36.6 ± 0.3 | 581 ± 67 | 6.9 ± 0.1 | 1.2 ± 0.0 | 2.5 ± 0.0 | 0.981 / 0.975 | 0.000 / 0.000 | 16.5 % |
| true own clusters \| top or second, plus the displaced ranker's top | 20.9 ± 1.0 | 88.1 ± 1.0 (679) | 328 ± 30 | 37.1 ± 0.3 | 924 ± 86 | 6.8 ± 0.1 | 1.2 ± 0.0 | 2.5 ± 0.0 | 0.981 / 0.957 | 0.000 / 0.025 | 15.7 % |
| true own clusters \| top or second, plus the displaced ranker's top or second | 20.7 ± 1.0 | 88.4 ± 1.0 (681) | 327 ± 30 | 37.1 ± 0.3 | 928 ± 87 | 6.8 ± 0.1 | 1.2 ± 0.0 | 2.5 ± 0.0 | 0.981 / 0.957 | 0.000 / 0.025 | 15.6 % |
| today, stored candidates | 21.9 ± 1.1 | 91.6 ± 1.1 (1217) | 499 ± 54 | 38.1 ± 0.3 | 1490 ± 127 | 6.9 ± 0.1 | 1.2 ± 0.0 | 2.6 ± 0.0 |  | |  |
| inner top or second, plus the displaced ranker's top: as reported earlier | 22.4 ± 1.3 | 91.6 ± 1.0 (1177) | 518 ± 51 | 37.9 ± 0.3 | 1418 ± 128 | 6.9 ± 0.1 | 1.2 ± 0.0 | 2.6 ± 0.0 |  | |  |
| inner top or second, plus the displaced ranker's top or second: as reported earlier | 22.5 ± 1.3 | 91.6 ± 1.0 (1160) | 516 ± 51 | 38.0 ± 0.3 | 1417 ± 127 | 6.9 ± 0.1 | 1.2 ± 0.0 | 2.6 ± 0.0 |  | |  |
| inner top, plus the displaced ranker's top (t_d 0.3, P_d 30): as reported earlier | 23.7 ± 1.4 | 94.1 ± 1.0 (1572) | 494 ± 52 | 39.0 ± 0.3 | 1345 ± 128 | 6.9 ± 0.1 | 1.2 ± 0.0 | 2.7 ± 0.0 |  | |  |
| inner top, plus the displaced ranker's top (t_d 0.3, P_d 30): displaced on the broken-line candidates | 23.8 ± 1.4 | 94.3 ± 1.0 (1632) | 486 ± 55 | 39.1 ± 0.3 | 1349 ± 126 | 6.9 ± 0.1 | 1.2 ± 0.0 | 2.7 ± 0.0 |  | |  |
| top \| top or second, plus the displaced ranker's top \| price 200 (secondary) | 22.5 ± 1.2 | 91.5 ± 1.0 (1126) | 541 ± 60 | 37.9 ± 0.3 | 1465 ± 128 | 6.9 ± 0.1 | 1.2 ± 0.0 | 2.7 ± 0.0 |  | |  |
| top \| top or second, plus the displaced ranker's top or second \| price 200 (secondary) | 22.5 ± 1.2 | 91.7 ± 1.0 (1119) | 540 ± 60 | 38.0 ± 0.3 | 1468 ± 129 | 6.9 ± 0.1 | 1.2 ± 0.0 | 2.7 ± 0.0 |  | |  |
| top or second \| top or second, plus the displaced ranker's top \| price 200 (secondary) | 22.1 ± 1.0 | 91.9 ± 1.0 (1367) | 586 ± 66 | 38.2 ± 0.3 | 1598 ± 137 | 6.9 ± 0.1 | 1.2 ± 0.0 | 2.7 ± 0.0 |  | |  |
| top or second \| top or second, plus the displaced ranker's top or second \| price 200 (secondary) | 22.1 ± 1.1 | 92.1 ± 1.0 (1356) | 579 ± 66 | 38.2 ± 0.3 | 1600 ± 138 | 6.9 ± 0.1 | 1.2 ± 0.0 | 2.7 ± 0.0 |  | |  |
| top or skip \| true own clusters \| price 50 (secondary) | 19.7 ± 0.8 | 87.2 ± 0.9 (653) | 265 ± 29 | 36.9 ± 0.3 | 930 ± 116 | 6.8 ± 0.1 | 1.2 ± 0.0 | 2.5 ± 0.0 |  | |  |
| top or skip \| top or second, plus the displaced ranker's top \| price 50 (secondary) | 21.2 ± 1.0 | 89.7 ± 1.0 (878) | 435 ± 45 | 37.5 ± 0.3 | 1251 ± 112 | 6.7 ± 0.1 | 1.2 ± 0.0 | 2.6 ± 0.0 |  | |  |
| top or skip \| top or second, plus the displaced ranker's top or second \| price 50 (secondary) | 21.1 ± 1.0 | 90.0 ± 1.0 (881) | 434 ± 44 | 37.6 ± 0.3 | 1252 ± 113 | 6.7 ± 0.1 | 1.2 ± 0.0 | 2.6 ± 0.0 |  | |  |
| top, second or skip \| top or second \| price 200 (secondary) | 22.0 ± 1.1 | 91.3 ± 1.1 (1256) | 737 ± 71 | 38.0 ± 0.3 | 1782 ± 121 | 7.0 ± 0.1 | 1.2 ± 0.0 | 2.7 ± 0.0 |  | |  |

**Changes against today's pairing, TTbar test, paired errors** (b/c d0 / prompt z0 core / prompt z0 95 % / displaced d0 / prompt d0 / 1/R / φ0 / tan λ)

| outer option \| inner option | change |
|---|---|
| top \| top | +2.0 ± 0.7 / +2.5 ± 0.5 / +450 ± 80 / +301 ± 39 / +0.9 ± 0.1 / +0.3 ± 0.0 / +0.04 ± 0.00 / +0.10 ± 0.01 |
| top \| top or second | +0.9 ± 0.5 / -0.0 ± 0.3 / -48 ± 53 / +282 ± 39 / -0.1 ± 0.1 / +0.2 ± 0.0 / +0.01 ± 0.00 / +0.02 ± 0.01 |
| top \| top or skip | +1.2 ± 0.4 / +1.5 ± 0.3 / -2 ± 30 / -2 ± 16 / +0.6 ± 0.1 / +0.0 ± 0.0 / +0.02 ± 0.00 / +0.04 ± 0.01 |
| top \| true own clusters | -1.0 ± 0.5 / -2.5 ± 0.4 / -485 ± 78 / -188 ± 34 / -0.6 ± 0.1 / +0.1 ± 0.0 / -0.01 ± 0.00 / -0.05 ± 0.01 |
| top \| top or second, plus the displaced ranker's top | +0.6 ± 0.6 / -0.0 ± 0.2 / -24 ± 46 / +15 ± 16 / -0.1 ± 0.1 / +0.0 ± 0.0 / -0.00 ± 0.00 / +0.01 ± 0.01 |
| top \| top or second, plus the displaced ranker's top or second | +0.6 ± 0.6 / +0.2 ± 0.3 / -14 ± 46 / +14 ± 16 / +0.0 ± 0.1 / +0.0 ± 0.0 / -0.00 ± 0.00 / +0.01 ± 0.01 |
| top or second \| top | +1.7 ± 0.9 / +3.0 ± 0.5 / +732 ± 159 / +339 ± 48 / +1.1 ± 0.2 / +0.3 ± 0.0 / +0.04 ± 0.00 / +0.11 ± 0.01 |
| top or second \| top or second | +0.5 ± 0.6 / +0.5 ± 0.4 / +227 ± 114 / +301 ± 46 / +0.2 ± 0.1 / +0.2 ± 0.0 / +0.01 ± 0.00 / +0.04 ± 0.01 |
| top or second \| top or skip | +0.6 ± 0.6 / +2.2 ± 0.4 / +198 ± 88 / +33 ± 25 / +0.7 ± 0.1 / +0.1 ± 0.0 / +0.02 ± 0.00 / +0.06 ± 0.01 |
| top or second \| top, second or skip | -0.4 ± 0.5 / +0.7 ± 0.3 / +186 ± 93 / +35 ± 22 / +0.2 ± 0.1 / +0.0 ± 0.0 / +0.01 ± 0.00 / +0.03 ± 0.01 |
| top or second \| true own clusters | -1.3 ± 0.6 / -1.4 ± 0.5 / -261 ± 71 / -172 ± 35 / -0.2 ± 0.2 / +0.1 ± 0.0 / +0.00 ± 0.00 / -0.02 ± 0.02 |
| top or second \| top or second, plus the displaced ranker's top | +0.1 ± 0.5 / +0.7 ± 0.4 / +218 ± 105 / +46 ± 26 / +0.2 ± 0.1 / +0.0 ± 0.0 / +0.01 ± 0.00 / +0.04 ± 0.01 |
| top or second \| top or second, plus the displaced ranker's top or second | -0.1 ± 0.5 / +0.8 ± 0.4 / +207 ± 106 / +42 ± 26 / +0.2 ± 0.1 / +0.0 ± 0.0 / +0.00 ± 0.00 / +0.04 ± 0.01 |
| top or skip \| top | +0.8 ± 0.7 / +0.3 ± 0.5 / -73 ± 66 / +183 ± 39 / +0.3 ± 0.1 / +0.2 ± 0.0 / +0.01 ± 0.00 / +0.02 ± 0.01 |
| top or skip \| top or second | -0.7 ± 0.5 / -2.2 ± 0.4 / -354 ± 69 / +121 ± 35 / -0.5 ± 0.1 / +0.1 ± 0.0 / -0.02 ± 0.00 / -0.05 ± 0.01 |
| top or skip \| top or skip | -0.3 ± 0.5 / -0.8 ± 0.4 / -379 ± 65 / -46 ± 25 / -0.0 ± 0.1 / -0.0 ± 0.0 / -0.00 ± 0.00 / -0.03 ± 0.01 |
| top or skip \| top, second or skip | -1.0 ± 0.4 / -2.4 ± 0.3 / -394 ± 67 / -51 ± 22 / -0.6 ± 0.1 / -0.1 ± 0.0 / -0.02 ± 0.00 / -0.07 ± 0.01 |
| top or skip \| true own clusters | -2.0 ± 0.6 / -4.4 ± 0.5 / -569 ± 83 / -224 ± 35 / -1.1 ± 0.2 / +0.0 ± 0.0 / -0.03 ± 0.00 / -0.12 ± 0.01 |
| top or skip \| top or second, plus the displaced ranker's top | -0.6 ± 0.5 / -2.1 ± 0.4 / -384 ± 70 / -51 ± 23 / -0.6 ± 0.1 / -0.1 ± 0.0 / -0.02 ± 0.00 / -0.06 ± 0.01 |
| top or skip \| top or second, plus the displaced ranker's top or second | -0.7 ± 0.5 / -1.9 ± 0.3 / -387 ± 69 / -48 ± 23 / -0.6 ± 0.1 / -0.1 ± 0.0 / -0.02 ± 0.00 / -0.05 ± 0.01 |
| top, second or skip \| top | +1.3 ± 0.9 / +2.0 ± 0.5 / +556 ± 151 / +260 ± 47 / +0.7 ± 0.2 / +0.2 ± 0.0 / +0.02 ± 0.00 / +0.08 ± 0.01 |
| top, second or skip \| top or second | +0.0 ± 0.6 / -0.4 ± 0.4 / +74 ± 95 / +204 ± 41 / -0.2 ± 0.1 / +0.1 ± 0.0 / -0.00 ± 0.00 / +0.01 ± 0.01 |
| top, second or skip \| top or skip | +0.2 ± 0.6 / +0.9 ± 0.5 / -62 ± 74 / +3 ± 31 / +0.4 ± 0.1 / +0.0 ± 0.0 / +0.01 ± 0.00 / +0.03 ± 0.01 |
| top, second or skip \| top, second or skip | -0.7 ± 0.5 / -0.7 ± 0.4 / -86 ± 73 / +5 ± 27 / -0.2 ± 0.1 / -0.0 ± 0.0 / -0.01 ± 0.00 / -0.01 ± 0.01 |
| top, second or skip \| true own clusters | -1.7 ± 0.6 / -2.0 ± 0.5 / -297 ± 71 / -199 ± 36 / -0.3 ± 0.2 / +0.1 ± 0.0 / -0.00 ± 0.00 / -0.04 ± 0.02 |
| top, second or skip \| top or second, plus the displaced ranker's top | -0.2 ± 0.5 / -0.4 ± 0.4 / -45 ± 80 / +27 ± 30 / -0.2 ± 0.1 / -0.0 ± 0.0 / -0.01 ± 0.00 / +0.00 ± 0.01 |
| top, second or skip \| top or second, plus the displaced ranker's top or second | -0.3 ± 0.5 / -0.2 ± 0.4 / -69 ± 77 / +28 ± 30 / -0.2 ± 0.1 / -0.0 ± 0.0 / -0.01 ± 0.00 / +0.00 ± 0.01 |
| true own clusters \| top | -0.0 ± 0.6 / -0.6 ± 0.5 / -336 ± 75 / +51 ± 38 / -0.1 ± 0.1 / +0.2 ± 0.0 / +0.01 ± 0.00 / -0.01 ± 0.01 |
| true own clusters \| top or second | -0.9 ± 0.5 / -3.4 ± 0.5 / -519 ± 85 / +25 ± 34 / -0.9 ± 0.1 / +0.1 ± 0.0 / -0.02 ± 0.00 / -0.09 ± 0.01 |
| true own clusters \| top or skip | -0.8 ± 0.5 / -1.9 ± 0.5 / -520 ± 84 / -160 ± 36 / -0.4 ± 0.1 / -0.0 ± 0.0 / -0.01 ± 0.00 / -0.08 ± 0.01 |
| true own clusters \| top, second or skip | -1.4 ± 0.5 / -3.5 ± 0.4 / -541 ± 86 / -169 ± 34 / -0.9 ± 0.1 / -0.1 ± 0.0 / -0.03 ± 0.00 / -0.11 ± 0.01 |
| true own clusters \| true own clusters | -2.3 ± 0.7 / -5.4 ± 0.5 / -645 ± 88 / -282 ± 41 / -1.5 ± 0.2 / +0.0 ± 0.0 / -0.04 ± 0.01 / -0.15 ± 0.02 |
| true own clusters \| top or second, plus the displaced ranker's top | -1.0 ± 0.6 / -3.5 ± 0.5 / -538 ± 85 / -170 ± 36 / -1.0 ± 0.1 / -0.1 ± 0.0 / -0.03 ± 0.00 / -0.10 ± 0.01 |
| true own clusters \| top or second, plus the displaced ranker's top or second | -1.1 ± 0.6 / -3.2 ± 0.5 / -536 ± 84 / -172 ± 36 / -1.0 ± 0.1 / -0.1 ± 0.0 / -0.03 ± 0.00 / -0.09 ± 0.01 |
| today, stored candidates | -0.0 ± 0.0 / +0.0 ± 0.0 / -0 ± 0 / +0 ± 0 / -0.0 ± 0.0 / +0.0 ± 0.0 / +0.00 ± 0.00 / +0.00 ± 0.00 |
| inner top or second, plus the displaced ranker's top: as reported earlier | +0.5 ± 0.6 / -0.0 ± 0.2 / -40 ± 45 / +20 ± 16 / -0.1 ± 0.1 / +0.0 ± 0.0 / -0.00 ± 0.00 / +0.00 ± 0.01 |
| inner top or second, plus the displaced ranker's top or second: as reported earlier | +0.6 ± 0.6 / +0.0 ± 0.3 / -57 ± 44 / +17 ± 16 / -0.1 ± 0.1 / +0.0 ± 0.0 / -0.00 ± 0.00 / +0.00 ± 0.01 |
| inner top, plus the displaced ranker's top (t_d 0.3, P_d 30): as reported earlier | +1.8 ± 0.7 / +2.5 ± 0.4 / +355 ± 64 / -5 ± 24 / +0.9 ± 0.1 / +0.0 ± 0.0 / +0.02 ± 0.00 / +0.06 ± 0.01 |
| inner top, plus the displaced ranker's top (t_d 0.3, P_d 30): displaced on the broken-line candidates | +1.9 ± 0.7 / +2.7 ± 0.4 / +415 ± 70 / -13 ± 23 / +1.0 ± 0.1 / +0.0 ± 0.0 / +0.02 ± 0.00 / +0.08 ± 0.01 |
| top \| top or second, plus the displaced ranker's top \| price 200 (secondary) | +0.6 ± 0.6 / -0.1 ± 0.3 / -91 ± 47 / +43 ± 23 / -0.1 ± 0.1 / +0.1 ± 0.0 / -0.00 ± 0.00 / +0.01 ± 0.01 |
| top \| top or second, plus the displaced ranker's top or second \| price 200 (secondary) | +0.6 ± 0.6 / +0.1 ± 0.3 / -98 ± 45 / +42 ± 23 / -0.1 ± 0.1 / +0.1 ± 0.0 / -0.00 ± 0.00 / +0.01 ± 0.01 |
| top or second \| top or second, plus the displaced ranker's top \| price 200 (secondary) | +0.2 ± 0.5 / +0.3 ± 0.4 / +149 ± 111 / +87 ± 33 / +0.1 ± 0.1 / +0.1 ± 0.0 / +0.00 ± 0.00 / +0.03 ± 0.01 |
| top or second \| top or second, plus the displaced ranker's top or second \| price 200 (secondary) | +0.2 ± 0.5 / +0.5 ± 0.4 / +139 ± 107 / +80 ± 33 / +0.2 ± 0.1 / +0.1 ± 0.0 / +0.00 ± 0.00 / +0.03 ± 0.01 |
| top or skip \| true own clusters \| price 50 (secondary) | -2.1 ± 0.6 / -4.4 ± 0.5 / -564 ± 83 / -233 ± 36 / -1.2 ± 0.2 / -0.0 ± 0.0 / -0.03 ± 0.00 / -0.12 ± 0.01 |
| top or skip \| top or second, plus the displaced ranker's top \| price 50 (secondary) | -0.7 ± 0.5 / -1.9 ± 0.4 / -339 ± 67 / -63 ± 27 / -0.6 ± 0.1 / -0.1 ± 0.0 / -0.02 ± 0.00 / -0.05 ± 0.01 |
| top or skip \| top or second, plus the displaced ranker's top or second \| price 50 (secondary) | -0.8 ± 0.5 / -1.6 ± 0.4 / -336 ± 66 / -64 ± 27 / -0.5 ± 0.1 / -0.1 ± 0.0 / -0.03 ± 0.00 / -0.05 ± 0.01 |
| top, second or skip \| top or second \| price 200 (secondary) | +0.1 ± 0.6 / -0.3 ± 0.4 / +39 ± 92 / +238 ± 42 / -0.1 ± 0.1 / +0.1 ± 0.0 / +0.00 ± 0.00 / +0.01 ± 0.01 |

**All pairings, H→ττ test** (the b/c-daughter column is empty: 25 b/c daughters, fewer than the 40 a width needs; prompt d0 has its own column) (core ± error, µm; 1/R in 1e-5 /cm, φ0 in mrad, tan λ in 1e-3; prompt tracks for 1/R, φ0, tan λ)

| outer option \| inner option | b/c d0 | prompt z0 (95 %) | displaced d0 | prompt d0 | displaced not b/c d0 | 1/R | φ0 | tan λ | own kept outer / inner | kept not own outer / inner | χ² tail |
|---|---|---|---|---|---|---|---|---|---|---|---|
| seedlessRefit | — | 92.0 ± 2.4 (1477) | 741 ± 132 | 37.3 ± 0.6 | 772 ± 131 | 8.0 ± 0.2 | 1.2 ± 0.0 | 2.6 ± 0.1 |  | |  |
| top \| top | — | 97.8 ± 2.7 (1747) | 1291 ± 263 | 39.4 ± 0.6 | 1449 ± 261 | 7.3 ± 0.1 | 1.3 ± 0.0 | 2.9 ± 0.1 | 0.965 / 0.950 | 0.036 / 0.043 | 21.4 % |
| top \| top or second | — | 93.9 ± 2.6 (1101) | 1167 ± 252 | 38.3 ± 0.6 | 1218 ± 252 | 7.2 ± 0.1 | 1.3 ± 0.0 | 2.8 ± 0.1 | 0.965 / 0.953 | 0.036 / 0.040 | 19.5 % |
| top \| top or skip | — | 97.5 ± 2.7 (1264) | 932 ± 217 | 39.4 ± 0.5 | 998 ± 230 | 7.0 ± 0.1 | 1.3 ± 0.0 | 2.8 ± 0.1 | 0.965 / 0.937 | 0.036 / 0.024 | 17.7 % |
| top \| top, second or skip | — | 95.1 ± 2.6 (1243) | 855 ± 225 | 38.6 ± 0.5 | 914 ± 237 | 7.0 ± 0.1 | 1.3 ± 0.0 | 2.8 ± 0.1 | 0.965 / 0.941 | 0.036 / 0.026 | 16.7 % |
| top \| true own clusters | — | 92.2 ± 2.6 (750) | 570 ± 167 | 38.0 ± 0.6 | 642 ± 175 | 7.2 ± 0.1 | 1.2 ± 0.0 | 2.7 ± 0.1 | 0.965 / 0.967 | 0.036 / 0.000 | 18.2 % |
| top \| top or second, plus the displaced ranker's top | — | 94.1 ± 2.6 (1101) | 834 ± 227 | 38.5 ± 0.6 | 918 ± 244 | 7.1 ± 0.1 | 1.3 ± 0.0 | 2.8 ± 0.1 | 0.965 / 0.944 | 0.036 / 0.023 | 17.1 % |
| top \| top or second, plus the displaced ranker's top or second | — | 93.8 ± 2.5 (1063) | 882 ± 237 | 38.4 ± 0.6 | 946 ± 248 | 7.0 ± 0.1 | 1.3 ± 0.0 | 2.8 ± 0.1 | 0.965 / 0.944 | 0.036 / 0.023 | 17.0 % |
| top or second \| top | — | 97.7 ± 2.7 (1991) | 1362 ± 252 | 39.4 ± 0.6 | 1473 ± 256 | 7.3 ± 0.1 | 1.3 ± 0.0 | 2.9 ± 0.1 | 0.965 / 0.944 | 0.036 / 0.039 | 19.6 % |
| top or second \| top or second | — | 94.3 ± 2.8 (1227) | 1222 ± 245 | 38.5 ± 0.6 | 1244 ± 247 | 7.1 ± 0.1 | 1.3 ± 0.0 | 2.8 ± 0.1 | 0.966 / 0.947 | 0.035 / 0.036 | 17.8 % |
| top or second \| top or skip | — | 97.7 ± 2.8 (1404) | 1022 ± 215 | 39.4 ± 0.6 | 1079 ± 221 | 7.1 ± 0.1 | 1.3 ± 0.0 | 2.8 ± 0.1 | 0.965 / 0.934 | 0.036 / 0.024 | 16.4 % |
| top or second \| top, second or skip | — | 94.9 ± 2.8 (1284) | 879 ± 215 | 38.7 ± 0.6 | 999 ± 223 | 7.0 ± 0.1 | 1.3 ± 0.0 | 2.8 ± 0.1 | 0.966 / 0.938 | 0.035 / 0.026 | 15.5 % |
| top or second \| true own clusters | — | 93.9 ± 2.6 (990) | 595 ± 187 | 38.9 ± 0.6 | 676 ± 201 | 7.1 ± 0.1 | 1.3 ± 0.0 | 2.8 ± 0.1 | 0.963 / 0.951 | 0.037 / 0.000 | 16.4 % |
| top or second \| top or second, plus the displaced ranker's top | — | 94.4 ± 2.7 (1286) | 879 ± 233 | 38.7 ± 0.6 | 1000 ± 245 | 7.0 ± 0.1 | 1.3 ± 0.0 | 2.8 ± 0.1 | 0.966 / 0.940 | 0.035 / 0.023 | 15.7 % |
| top or second \| top or second, plus the displaced ranker's top or second | — | 94.4 ± 2.7 (1296) | 879 ± 233 | 38.7 ± 0.6 | 1000 ± 245 | 7.0 ± 0.1 | 1.3 ± 0.0 | 2.8 ± 0.1 | 0.966 / 0.940 | 0.035 / 0.023 | 15.6 % |
| top or skip \| top | — | 96.0 ± 2.7 (1130) | 1233 ± 233 | 38.7 ± 0.6 | 1272 ± 239 | 7.2 ± 0.1 | 1.3 ± 0.0 | 2.8 ± 0.1 | 0.948 / 0.953 | 0.021 / 0.038 | 19.1 % |
| top or skip \| top or second | — | 92.7 ± 2.6 (843) | 1129 ± 212 | 37.9 ± 0.6 | 1198 ± 215 | 7.1 ± 0.1 | 1.2 ± 0.0 | 2.7 ± 0.1 | 0.951 / 0.956 | 0.020 / 0.036 | 17.3 % |
| top or skip \| top or skip | — | 95.3 ± 2.7 (888) | 824 ± 180 | 38.6 ± 0.5 | 908 ± 184 | 7.0 ± 0.1 | 1.2 ± 0.0 | 2.8 ± 0.1 | 0.957 / 0.945 | 0.023 / 0.025 | 15.8 % |
| top or skip \| top, second or skip | — | 92.6 ± 2.7 (856) | 806 ± 179 | 37.9 ± 0.5 | 854 ± 187 | 6.9 ± 0.1 | 1.2 ± 0.0 | 2.7 ± 0.1 | 0.957 / 0.948 | 0.023 / 0.027 | 14.9 % |
| top or skip \| true own clusters | — | 90.6 ± 2.7 (633) | 516 ± 144 | 37.7 ± 0.6 | 542 ± 153 | 7.0 ± 0.1 | 1.2 ± 0.0 | 2.7 ± 0.1 | 0.954 / 0.969 | 0.021 / 0.000 | 16.0 % |
| top or skip \| top or second, plus the displaced ranker's top | — | 92.6 ± 2.6 (823) | 768 ± 184 | 37.9 ± 0.6 | 835 ± 192 | 6.9 ± 0.1 | 1.2 ± 0.0 | 2.7 ± 0.1 | 0.954 / 0.951 | 0.022 / 0.025 | 15.2 % |
| top or skip \| top or second, plus the displaced ranker's top or second | — | 92.4 ± 2.6 (819) | 768 ± 184 | 37.8 ± 0.6 | 835 ± 192 | 6.9 ± 0.1 | 1.2 ± 0.0 | 2.7 ± 0.1 | 0.954 / 0.951 | 0.022 / 0.024 | 15.0 % |
| top, second or skip \| top | — | 97.3 ± 2.7 (1685) | 1262 ± 234 | 39.1 ± 0.6 | 1356 ± 240 | 7.2 ± 0.1 | 1.3 ± 0.0 | 2.8 ± 0.1 | 0.951 / 0.944 | 0.028 / 0.037 | 18.2 % |
| top, second or skip \| top or second | — | 94.1 ± 2.7 (1081) | 1180 ± 211 | 38.2 ± 0.6 | 1234 ± 214 | 7.0 ± 0.2 | 1.2 ± 0.0 | 2.8 ± 0.1 | 0.955 / 0.947 | 0.027 / 0.034 | 16.5 % |
| top, second or skip \| top or skip | — | 96.5 ± 2.7 (1190) | 1012 ± 195 | 39.1 ± 0.6 | 1122 ± 195 | 7.0 ± 0.1 | 1.3 ± 0.0 | 2.8 ± 0.1 | 0.959 / 0.936 | 0.029 / 0.025 | 15.4 % |
| top, second or skip \| top, second or skip | — | 93.9 ± 2.8 (1023) | 913 ± 177 | 38.2 ± 0.6 | 967 ± 183 | 6.9 ± 0.1 | 1.2 ± 0.0 | 2.7 ± 0.1 | 0.961 / 0.941 | 0.028 / 0.026 | 14.5 % |
| top, second or skip \| true own clusters | — | 93.5 ± 2.7 (971) | 517 ± 175 | 38.7 ± 0.6 | 569 ± 184 | 7.1 ± 0.2 | 1.3 ± 0.0 | 2.7 ± 0.1 | 0.954 / 0.950 | 0.032 / 0.000 | 15.3 % |
| top, second or skip \| top or second, plus the displaced ranker's top | — | 93.7 ± 2.7 (1061) | 971 ± 191 | 38.3 ± 0.6 | 1005 ± 203 | 6.9 ± 0.1 | 1.2 ± 0.0 | 2.8 ± 0.1 | 0.958 / 0.942 | 0.028 / 0.024 | 14.7 % |
| top, second or skip \| top or second, plus the displaced ranker's top or second | — | 93.6 ± 2.6 (1038) | 971 ± 191 | 38.2 ± 0.6 | 1005 ± 203 | 6.9 ± 0.1 | 1.2 ± 0.0 | 2.7 ± 0.1 | 0.958 / 0.942 | 0.028 / 0.024 | 14.6 % |
| true own clusters \| top | — | 94.5 ± 2.8 (887) | 1110 ± 192 | 38.6 ± 0.6 | 1131 ± 192 | 7.3 ± 0.1 | 1.3 ± 0.0 | 2.8 ± 0.1 | 0.984 / 0.962 | 0.000 / 0.041 | 19.9 % |
| true own clusters \| top or second | — | 91.1 ± 2.5 (697) | 961 ± 189 | 37.6 ± 0.6 | 1002 ± 190 | 7.1 ± 0.1 | 1.2 ± 0.0 | 2.7 ± 0.1 | 0.984 / 0.965 | 0.000 / 0.038 | 18.1 % |
| true own clusters \| top or skip | — | 94.5 ± 2.8 (766) | 676 ± 162 | 38.4 ± 0.5 | 721 ± 163 | 7.0 ± 0.1 | 1.2 ± 0.0 | 2.7 ± 0.1 | 0.984 / 0.952 | 0.000 / 0.025 | 16.2 % |
| true own clusters \| top, second or skip | — | 91.9 ± 2.6 (718) | 647 ± 140 | 37.8 ± 0.6 | 688 ± 146 | 6.9 ± 0.1 | 1.2 ± 0.0 | 2.7 ± 0.1 | 0.984 / 0.956 | 0.000 / 0.026 | 15.2 % |
| true own clusters \| true own clusters | — | 89.2 ± 2.5 (574) | 320 ± 61 | 37.6 ± 0.6 | 336 ± 65 | 7.1 ± 0.1 | 1.2 ± 0.0 | 2.6 ± 0.1 | 0.984 / 0.975 | 0.000 / 0.000 | 16.3 % |
| true own clusters \| top or second, plus the displaced ranker's top | — | 91.2 ± 2.5 (699) | 616 ± 122 | 37.7 ± 0.6 | 658 ± 127 | 7.0 ± 0.1 | 1.2 ± 0.0 | 2.7 ± 0.1 | 0.984 / 0.959 | 0.000 / 0.023 | 15.6 % |
| true own clusters \| top or second, plus the displaced ranker's top or second | — | 90.8 ± 2.5 (678) | 615 ± 118 | 37.6 ± 0.6 | 671 ± 125 | 7.0 ± 0.1 | 1.2 ± 0.0 | 2.7 ± 0.1 | 0.984 / 0.959 | 0.000 / 0.023 | 15.5 % |
| today, stored candidates | — | 95.1 ± 2.6 (1243) | 855 ± 225 | 38.6 ± 0.5 | 914 ± 237 | 7.0 ± 0.1 | 1.3 ± 0.0 | 2.8 ± 0.1 |  | |  |
| inner top or second, plus the displaced ranker's top: as reported earlier | — | 94.4 ± 2.6 (1101) | 823 ± 235 | 38.4 ± 0.6 | 905 ± 251 | 7.0 ± 0.1 | 1.3 ± 0.0 | 2.8 ± 0.1 |  | |  |
| inner top or second, plus the displaced ranker's top or second: as reported earlier | — | 93.9 ± 2.5 (1080) | 866 ± 242 | 38.4 ± 0.6 | 927 ± 255 | 7.0 ± 0.1 | 1.2 ± 0.0 | 2.8 ± 0.1 |  | |  |
| inner top, plus the displaced ranker's top (t_d 0.3, P_d 30): as reported earlier | — | 99.0 ± 2.7 (1493) | 803 ± 202 | 39.6 ± 0.5 | 846 ± 218 | 7.1 ± 0.1 | 1.3 ± 0.0 | 2.9 ± 0.1 |  | |  |
| inner top, plus the displaced ranker's top (t_d 0.3, P_d 30): displaced on the broken-line candidates | — | 98.8 ± 2.6 (1516) | 813 ± 206 | 39.6 ± 0.5 | 875 ± 216 | 7.1 ± 0.1 | 1.3 ± 0.0 | 2.9 ± 0.1 |  | |  |
| top \| top or second, plus the displaced ranker's top \| price 200 (secondary) | — | 93.8 ± 2.5 (1046) | 858 ± 220 | 38.4 ± 0.6 | 913 ± 230 | 7.1 ± 0.1 | 1.3 ± 0.0 | 2.8 ± 0.1 |  | |  |
| top \| top or second, plus the displaced ranker's top or second \| price 200 (secondary) | — | 93.7 ± 2.5 (1046) | 883 ± 230 | 38.2 ± 0.6 | 943 ± 237 | 7.0 ± 0.1 | 1.2 ± 0.0 | 2.8 ± 0.1 |  | |  |
| top or second \| top or second, plus the displaced ranker's top \| price 200 (secondary) | — | 93.9 ± 2.7 (1229) | 878 ± 223 | 38.6 ± 0.6 | 1011 ± 232 | 7.0 ± 0.1 | 1.3 ± 0.0 | 2.8 ± 0.1 |  | |  |
| top or second \| top or second, plus the displaced ranker's top or second \| price 200 (secondary) | — | 94.0 ± 2.7 (1232) | 878 ± 223 | 38.6 ± 0.7 | 1011 ± 232 | 7.0 ± 0.1 | 1.3 ± 0.0 | 2.8 ± 0.1 |  | |  |
| top or skip \| true own clusters \| price 50 (secondary) | — | 90.9 ± 2.7 (653) | 510 ± 146 | 37.7 ± 0.6 | 540 ± 156 | 7.0 ± 0.1 | 1.2 ± 0.0 | 2.7 ± 0.1 |  | |  |
| top or skip \| top or second, plus the displaced ranker's top \| price 50 (secondary) | — | 92.8 ± 2.5 (834) | 740 ± 170 | 37.9 ± 0.6 | 794 ± 174 | 6.9 ± 0.1 | 1.2 ± 0.0 | 2.7 ± 0.1 |  | |  |
| top or skip \| top or second, plus the displaced ranker's top or second \| price 50 (secondary) | — | 92.6 ± 2.5 (829) | 740 ± 170 | 37.8 ± 0.6 | 794 ± 174 | 6.9 ± 0.1 | 1.2 ± 0.0 | 2.7 ± 0.1 |  | |  |
| top, second or skip \| top or second \| price 200 (secondary) | — | 93.8 ± 2.8 (1066) | 1173 ± 216 | 38.3 ± 0.6 | 1225 ± 222 | 7.1 ± 0.1 | 1.2 ± 0.0 | 2.8 ± 0.1 |  | |  |

**Changes against today's pairing, H→ττ test, paired errors** (b/c d0 / prompt z0 core / prompt z0 95 % / displaced d0 / prompt d0 / 1/R / φ0 / tan λ)

| outer option \| inner option | change |
|---|---|
| top \| top | — / +2.7 ± 1.0 / +504 ± 182 / +435 ± 138 / +0.8 ± 0.3 / +0.3 ± 0.1 / +0.03 ± 0.01 / +0.07 ± 0.03 |
| top \| top or second | — / -1.1 ± 0.6 / -142 ± 136 / +312 ± 114 / -0.3 ± 0.2 / +0.2 ± 0.1 / +0.00 ± 0.01 / -0.02 ± 0.02 |
| top \| top or skip | — / +2.5 ± 0.9 / +21 ± 74 / +76 ± 60 / +0.8 ± 0.3 / +0.0 ± 0.0 / +0.01 ± 0.01 / +0.03 ± 0.03 |
| top \| true own clusters | — / -2.9 ± 1.1 / -493 ± 172 / -286 ± 112 / -0.6 ± 0.3 / +0.2 ± 0.1 / -0.01 ± 0.01 / -0.09 ± 0.02 |
| top \| top or second, plus the displaced ranker's top | — / -0.9 ± 0.5 / -143 ± 97 / -21 ± 68 / -0.1 ± 0.2 / +0.0 ± 0.0 / +0.00 ± 0.01 / -0.02 ± 0.02 |
| top \| top or second, plus the displaced ranker's top or second | — / -1.3 ± 0.5 / -181 ± 93 / +27 ± 81 / -0.2 ± 0.2 / +0.0 ± 0.0 / -0.00 ± 0.01 / -0.04 ± 0.02 |
| top or second \| top | — / +2.6 ± 1.0 / +748 ± 277 / +507 ± 136 / +0.8 ± 0.3 / +0.3 ± 0.1 / +0.03 ± 0.01 / +0.07 ± 0.04 |
| top or second \| top or second | — / -0.7 ± 0.9 / -16 ± 190 / +367 ± 106 / -0.1 ± 0.3 / +0.1 ± 0.1 / +0.00 ± 0.01 / -0.03 ± 0.03 |
| top or second \| top or skip | — / +2.6 ± 0.9 / +161 ± 193 / +167 ± 91 / +0.8 ± 0.3 / +0.1 ± 0.1 / +0.02 ± 0.01 / +0.02 ± 0.03 |
| top or second \| top, second or skip | — / -0.2 ± 0.9 / +41 ± 158 / +24 ± 78 / +0.1 ± 0.2 / -0.0 ± 0.0 / +0.00 ± 0.01 / -0.02 ± 0.02 |
| top or second \| true own clusters | — / -1.2 ± 1.2 / -253 ± 172 / -260 ± 104 / +0.3 ± 0.3 / +0.1 ± 0.1 / +0.01 ± 0.01 / -0.04 ± 0.03 |
| top or second \| top or second, plus the displaced ranker's top | — / -0.7 ± 0.8 / +43 ± 164 / +24 ± 78 / +0.1 ± 0.2 / +0.0 ± 0.0 / +0.00 ± 0.01 / -0.01 ± 0.03 |
| top or second \| top or second, plus the displaced ranker's top or second | — / -0.7 ± 0.9 / +52 ± 167 / +24 ± 78 / +0.1 ± 0.3 / -0.0 ± 0.1 / +0.00 ± 0.01 / -0.02 ± 0.03 |
| top or skip \| top | — / +0.9 ± 1.1 / -114 ± 135 / +378 ± 151 / +0.1 ± 0.3 / +0.2 ± 0.1 / +0.01 ± 0.01 / +0.01 ± 0.04 |
| top or skip \| top or second | — / -2.4 ± 0.7 / -400 ± 136 / +274 ± 117 / -0.7 ± 0.2 / +0.1 ± 0.0 / -0.01 ± 0.01 / -0.06 ± 0.02 |
| top or skip \| top or skip | — / +0.2 ± 0.9 / -355 ± 139 / -31 ± 105 / -0.0 ± 0.3 / -0.0 ± 0.0 / -0.00 ± 0.01 / -0.03 ± 0.03 |
| top or skip \| top, second or skip | — / -2.5 ± 0.6 / -387 ± 129 / -49 ± 89 / -0.7 ± 0.2 / -0.1 ± 0.0 / -0.01 ± 0.01 / -0.08 ± 0.02 |
| top or skip \| true own clusters | — / -4.5 ± 1.3 / -610 ± 184 / -339 ± 127 / -0.9 ± 0.3 / +0.0 ± 0.1 / -0.02 ± 0.01 / -0.14 ± 0.03 |
| top or skip \| top or second, plus the displaced ranker's top | — / -2.5 ± 0.7 / -421 ± 140 / -87 ± 87 / -0.7 ± 0.2 / -0.1 ± 0.0 / -0.01 ± 0.01 / -0.09 ± 0.02 |
| top or skip \| top or second, plus the displaced ranker's top or second | — / -2.7 ± 0.7 / -424 ± 143 / -87 ± 87 / -0.8 ± 0.2 / -0.1 ± 0.0 / -0.02 ± 0.01 / -0.10 ± 0.02 |
| top, second or skip \| top | — / +2.2 ± 1.1 / +442 ± 251 / +407 ± 146 / +0.5 ± 0.3 / +0.2 ± 0.1 / +0.02 ± 0.01 / +0.03 ± 0.04 |
| top, second or skip \| top or second | — / -1.0 ± 0.9 / -162 ± 175 / +325 ± 108 / -0.4 ± 0.3 / +0.0 ± 0.1 / -0.01 ± 0.01 / -0.04 ± 0.03 |
| top, second or skip \| top or skip | — / +1.4 ± 1.0 / -54 ± 160 / +157 ± 113 / +0.5 ± 0.3 / -0.0 ± 0.1 / +0.00 ± 0.01 / -0.01 ± 0.03 |
| top, second or skip \| top, second or skip | — / -1.2 ± 1.0 / -221 ± 145 / +58 ± 103 / -0.4 ± 0.2 / -0.1 ± 0.0 / -0.01 ± 0.01 / -0.05 ± 0.03 |
| top, second or skip \| true own clusters | — / -1.5 ± 1.2 / -272 ± 186 / -338 ± 114 / +0.1 ± 0.3 / +0.1 ± 0.1 / +0.00 ± 0.01 / -0.07 ± 0.03 |
| top, second or skip \| top or second, plus the displaced ranker's top | — / -1.4 ± 0.9 / -182 ± 159 / +116 ± 98 / -0.3 ± 0.3 / -0.1 ± 0.1 / -0.00 ± 0.01 / -0.04 ± 0.03 |
| top, second or skip \| top or second, plus the displaced ranker's top or second | — / -1.5 ± 1.0 / -205 ± 159 / +116 ± 98 / -0.4 ± 0.3 / -0.1 ± 0.1 / -0.01 ± 0.01 / -0.05 ± 0.03 |
| true own clusters \| top | — / -0.6 ± 1.2 / -356 ± 179 / +255 ± 177 / +0.0 ± 0.3 / +0.3 ± 0.1 / +0.01 ± 0.01 / -0.01 ± 0.03 |
| true own clusters \| top or second | — / -3.9 ± 0.8 / -546 ± 180 / +105 ± 167 / -1.0 ± 0.2 / +0.1 ± 0.1 / -0.02 ± 0.01 / -0.12 ± 0.03 |
| true own clusters \| top or skip | — / -0.5 ± 1.0 / -478 ± 179 / -179 ± 152 / -0.2 ± 0.2 / +0.0 ± 0.0 / -0.01 ± 0.01 / -0.06 ± 0.03 |
| true own clusters \| top, second or skip | — / -3.2 ± 0.8 / -525 ± 178 / -208 ± 150 / -0.8 ± 0.2 / -0.1 ± 0.0 / -0.02 ± 0.01 / -0.10 ± 0.02 |
| true own clusters \| true own clusters | — / -5.8 ± 1.3 / -669 ± 194 / -535 ± 184 / -1.0 ± 0.3 / +0.1 ± 0.0 / -0.02 ± 0.01 / -0.16 ± 0.03 |
| true own clusters \| top or second, plus the displaced ranker's top | — / -3.9 ± 0.9 / -544 ± 183 / -239 ± 154 / -0.9 ± 0.2 / -0.0 ± 0.0 / -0.02 ± 0.01 / -0.13 ± 0.03 |
| true own clusters \| top or second, plus the displaced ranker's top or second | — / -4.3 ± 0.9 / -566 ± 184 / -240 ± 153 / -1.0 ± 0.2 / -0.0 ± 0.0 / -0.02 ± 0.01 / -0.13 ± 0.03 |
| today, stored candidates | — / -0.0 ± 0.0 / +0 ± 0 / +0 ± 0 / +0.0 ± 0.0 / -0.0 ± 0.0 / -0.00 ± 0.00 / +0.00 ± 0.00 |
| inner top or second, plus the displaced ranker's top: as reported earlier | — / -0.7 ± 0.5 / -143 ± 100 / -32 ± 69 / -0.2 ± 0.2 / +0.0 ± 0.0 / -0.00 ± 0.00 / -0.00 ± 0.02 |
| inner top or second, plus the displaced ranker's top or second: as reported earlier | — / -1.1 ± 0.5 / -163 ± 94 / +11 ± 81 / -0.2 ± 0.2 / +0.0 ± 0.0 / -0.00 ± 0.01 / -0.01 ± 0.02 |
| inner top, plus the displaced ranker's top (t_d 0.3, P_d 30): as reported earlier | — / +4.0 ± 1.2 / +249 ± 128 / -52 ± 95 / +1.0 ± 0.2 / +0.1 ± 0.0 / +0.01 ± 0.01 / +0.07 ± 0.03 |
| inner top, plus the displaced ranker's top (t_d 0.3, P_d 30): displaced on the broken-line candidates | — / +3.8 ± 1.2 / +273 ± 129 / -42 ± 96 / +1.0 ± 0.2 / +0.1 ± 0.0 / +0.02 ± 0.01 / +0.06 ± 0.03 |
| top \| top or second, plus the displaced ranker's top \| price 200 (secondary) | — / -1.2 ± 0.5 / -198 ± 98 / +3 ± 60 / -0.2 ± 0.2 / +0.1 ± 0.0 / -0.00 ± 0.01 / -0.03 ± 0.02 |
| top \| top or second, plus the displaced ranker's top or second \| price 200 (secondary) | — / -1.3 ± 0.6 / -198 ± 96 / +28 ± 76 / -0.4 ± 0.2 / +0.0 ± 0.0 / -0.00 ± 0.01 / -0.04 ± 0.02 |
| top or second \| top or second, plus the displaced ranker's top \| price 200 (secondary) | — / -1.1 ± 0.8 / -14 ± 151 / +23 ± 77 / -0.0 ± 0.3 / +0.0 ± 0.0 / +0.00 ± 0.01 / -0.02 ± 0.03 |
| top or second \| top or second, plus the displaced ranker's top or second \| price 200 (secondary) | — / -1.1 ± 0.9 / -12 ± 153 / +23 ± 77 / -0.0 ± 0.3 / +0.0 ± 0.1 / +0.00 ± 0.01 / -0.03 ± 0.03 |
| top or skip \| true own clusters \| price 50 (secondary) | — / -4.2 ± 1.3 / -590 ± 184 / -345 ± 127 / -0.9 ± 0.3 / -0.0 ± 0.1 / -0.03 ± 0.01 / -0.14 ± 0.03 |
| top or skip \| top or second, plus the displaced ranker's top \| price 50 (secondary) | — / -2.3 ± 0.8 / -409 ± 140 / -115 ± 101 / -0.7 ± 0.2 / -0.1 ± 0.0 / -0.02 ± 0.01 / -0.10 ± 0.03 |
| top or skip \| top or second, plus the displaced ranker's top or second \| price 50 (secondary) | — / -2.4 ± 0.8 / -414 ± 145 / -115 ± 101 / -0.8 ± 0.2 / -0.1 ± 0.0 / -0.02 ± 0.01 / -0.11 ± 0.03 |
| top, second or skip \| top or second \| price 200 (secondary) | — / -1.3 ± 0.9 / -177 ± 170 / +318 ± 107 / -0.3 ± 0.3 / +0.1 ± 0.1 / -0.01 ± 0.01 / -0.04 ± 0.03 |

**All pairings, combined test** (core ± error, µm; 1/R in 1e-5 /cm, φ0 in mrad, tan λ in 1e-3; prompt tracks for 1/R, φ0, tan λ)

| outer option \| inner option | b/c d0 | prompt z0 (95 %) | displaced d0 | prompt d0 | displaced not b/c d0 | 1/R | φ0 | tan λ | own kept outer / inner | kept not own outer / inner | χ² tail |
|---|---|---|---|---|---|---|---|---|---|---|---|
| seedlessRefit | 19.8 ± 0.8 | 89.8 ± 1.1 (1492) | 418 ± 54 | 36.4 ± 0.2 | 1040 ± 72 | 8.0 ± 0.1 | 1.2 ± 0.0 | 2.6 ± 0.0 |  | |  |
| top \| top | 23.6 ± 1.3 | 94.7 ± 1.2 (1675) | 866 ± 72 | 39.0 ± 0.3 | 1899 ± 125 | 7.2 ± 0.1 | 1.3 ± 0.0 | 2.8 ± 0.0 | 0.964 / 0.947 | 0.039 / 0.044 | 21.7 % |
| top \| top or second | 22.6 ± 1.2 | 91.9 ± 1.2 (1153) | 836 ± 68 | 38.1 ± 0.3 | 1701 ± 115 | 7.1 ± 0.1 | 1.2 ± 0.0 | 2.7 ± 0.0 | 0.964 / 0.950 | 0.039 / 0.042 | 19.9 % |
| top \| top or skip | 22.9 ± 1.1 | 93.6 ± 1.1 (1205) | 563 ± 56 | 38.9 ± 0.3 | 1363 ± 112 | 6.9 ± 0.1 | 1.2 ± 0.0 | 2.7 ± 0.0 | 0.964 / 0.936 | 0.039 / 0.024 | 18.2 % |
| top \| top, second or skip | 21.9 ± 1.0 | 92.1 ± 1.2 (1194) | 554 ± 54 | 38.2 ± 0.3 | 1372 ± 106 | 6.9 ± 0.1 | 1.2 ± 0.0 | 2.7 ± 0.0 | 0.964 / 0.940 | 0.039 / 0.026 | 17.3 % |
| top \| true own clusters | 20.8 ± 0.8 | 89.5 ± 1.1 (736) | 343 ± 31 | 37.5 ± 0.3 | 939 ± 104 | 7.0 ± 0.1 | 1.2 ± 0.0 | 2.6 ± 0.0 | 0.964 / 0.965 | 0.039 / 0.000 | 18.6 % |
| top \| top or second, plus the displaced ranker's top | 22.4 ± 1.1 | 92.0 ± 1.1 (1163) | 557 ± 51 | 38.1 ± 0.3 | 1324 ± 108 | 6.9 ± 0.1 | 1.2 ± 0.0 | 2.7 ± 0.0 | 0.964 / 0.941 | 0.039 / 0.024 | 17.5 % |
| top \| top or second, plus the displaced ranker's top or second | 22.4 ± 1.1 | 92.1 ± 1.1 (1160) | 557 ± 51 | 38.2 ± 0.3 | 1331 ± 111 | 6.9 ± 0.1 | 1.2 ± 0.0 | 2.7 ± 0.0 | 0.964 / 0.941 | 0.039 / 0.024 | 17.3 % |
| top or second \| top | 23.5 ± 1.3 | 95.1 ± 1.2 (1961) | 894 ± 83 | 39.2 ± 0.3 | 1955 ± 122 | 7.2 ± 0.1 | 1.3 ± 0.0 | 2.8 ± 0.0 | 0.962 / 0.940 | 0.040 / 0.039 | 19.9 % |
| top or second \| top or second | 22.3 ± 1.1 | 92.4 ± 1.1 (1409) | 860 ± 75 | 38.3 ± 0.3 | 1822 ± 112 | 7.1 ± 0.1 | 1.2 ± 0.0 | 2.7 ± 0.0 | 0.963 / 0.943 | 0.040 / 0.038 | 18.3 % |
| top or second \| top or skip | 22.4 ± 1.1 | 94.3 ± 1.2 (1407) | 590 ± 63 | 38.9 ± 0.3 | 1456 ± 116 | 6.9 ± 0.1 | 1.2 ± 0.0 | 2.7 ± 0.0 | 0.962 / 0.931 | 0.040 / 0.024 | 16.9 % |
| top or second \| top, second or skip | 21.4 ± 0.9 | 92.7 ± 1.2 (1369) | 589 ± 59 | 38.3 ± 0.3 | 1452 ± 106 | 6.9 ± 0.1 | 1.2 ± 0.0 | 2.7 ± 0.0 | 0.963 / 0.935 | 0.040 / 0.026 | 16.1 % |
| top or second \| true own clusters | 20.5 ± 0.8 | 90.8 ± 1.1 (945) | 354 ± 34 | 38.1 ± 0.3 | 988 ± 105 | 7.0 ± 0.1 | 1.2 ± 0.0 | 2.6 ± 0.0 | 0.961 / 0.951 | 0.041 / 0.000 | 16.9 % |
| top or second \| top or second, plus the displaced ranker's top | 21.9 ± 0.9 | 92.6 ± 1.1 (1389) | 601 ± 60 | 38.3 ± 0.3 | 1412 ± 109 | 6.9 ± 0.1 | 1.2 ± 0.0 | 2.7 ± 0.0 | 0.962 / 0.936 | 0.040 / 0.024 | 16.2 % |
| top or second \| top or second, plus the displaced ranker's top or second | 21.8 ± 0.9 | 92.7 ± 1.1 (1382) | 594 ± 60 | 38.3 ± 0.3 | 1420 ± 110 | 6.9 ± 0.1 | 1.2 ± 0.0 | 2.7 ± 0.0 | 0.963 / 0.936 | 0.040 / 0.024 | 16.0 % |
| top or skip \| top | 22.5 ± 1.1 | 92.5 ± 1.1 (1137) | 755 ± 69 | 38.4 ± 0.3 | 1681 ± 102 | 7.1 ± 0.1 | 1.2 ± 0.0 | 2.7 ± 0.0 | 0.947 / 0.950 | 0.023 / 0.039 | 19.2 % |
| top or skip \| top or second | 21.1 ± 1.0 | 89.9 ± 1.1 (862) | 712 ± 68 | 37.5 ± 0.3 | 1523 ± 102 | 6.9 ± 0.1 | 1.2 ± 0.0 | 2.6 ± 0.0 | 0.949 / 0.953 | 0.023 / 0.037 | 17.4 % |
| top or skip \| top or skip | 21.4 ± 1.0 | 91.4 ± 1.1 (840) | 503 ± 47 | 38.1 ± 0.3 | 1258 ± 98 | 6.8 ± 0.1 | 1.2 ± 0.0 | 2.6 ± 0.0 | 0.954 / 0.943 | 0.025 / 0.026 | 16.2 % |
| top or skip \| top, second or skip | 20.8 ± 0.8 | 89.7 ± 1.1 (825) | 499 ± 45 | 37.5 ± 0.3 | 1230 ± 95 | 6.8 ± 0.1 | 1.2 ± 0.0 | 2.6 ± 0.0 | 0.955 / 0.947 | 0.025 / 0.027 | 15.3 % |
| top or skip \| true own clusters | 19.8 ± 0.7 | 87.7 ± 1.0 (646) | 306 ± 29 | 37.0 ± 0.3 | 850 ± 92 | 6.9 ± 0.1 | 1.2 ± 0.0 | 2.6 ± 0.0 | 0.953 / 0.967 | 0.024 / 0.000 | 16.4 % |
| top or skip \| top or second, plus the displaced ranker's top | 21.2 ± 0.9 | 90.0 ± 1.1 (831) | 502 ± 44 | 37.4 ± 0.3 | 1207 ± 98 | 6.8 ± 0.1 | 1.2 ± 0.0 | 2.6 ± 0.0 | 0.953 / 0.948 | 0.024 / 0.025 | 15.4 % |
| top or skip \| top or second, plus the displaced ranker's top or second | 21.1 ± 0.9 | 90.1 ± 1.1 (827) | 505 ± 45 | 37.5 ± 0.3 | 1218 ± 98 | 6.8 ± 0.1 | 1.2 ± 0.0 | 2.6 ± 0.0 | 0.953 / 0.948 | 0.024 / 0.025 | 15.2 % |
| top, second or skip \| top | 23.0 ± 1.2 | 94.2 ± 1.2 (1769) | 826 ± 80 | 38.8 ± 0.3 | 1783 ± 104 | 7.1 ± 0.1 | 1.2 ± 0.0 | 2.7 ± 0.0 | 0.949 / 0.940 | 0.032 / 0.037 | 18.3 % |
| top, second or skip \| top or second | 21.8 ± 1.0 | 91.6 ± 1.2 (1251) | 783 ± 71 | 37.9 ± 0.3 | 1636 ± 107 | 7.0 ± 0.1 | 1.2 ± 0.0 | 2.7 ± 0.0 | 0.951 / 0.942 | 0.032 / 0.035 | 16.7 % |
| top, second or skip \| top or skip | 21.9 ± 1.1 | 93.1 ± 1.1 (1158) | 560 ± 57 | 38.5 ± 0.3 | 1398 ± 109 | 6.9 ± 0.1 | 1.2 ± 0.0 | 2.7 ± 0.0 | 0.956 / 0.934 | 0.033 / 0.025 | 15.7 % |
| top, second or skip \| top, second or skip | 21.0 ± 0.9 | 91.3 ± 1.2 (1100) | 575 ± 54 | 37.9 ± 0.3 | 1389 ± 100 | 6.9 ± 0.1 | 1.2 ± 0.0 | 2.6 ± 0.0 | 0.956 / 0.938 | 0.032 / 0.026 | 14.9 % |
| top, second or skip \| true own clusters | 20.0 ± 0.8 | 90.4 ± 1.1 (919) | 329 ± 31 | 37.9 ± 0.3 | 953 ± 96 | 6.9 ± 0.1 | 1.2 ± 0.0 | 2.6 ± 0.0 | 0.953 / 0.949 | 0.035 / 0.000 | 15.7 % |
| top, second or skip \| top or second, plus the displaced ranker's top | 21.5 ± 0.9 | 91.7 ± 1.1 (1142) | 587 ± 54 | 37.9 ± 0.3 | 1351 ± 103 | 6.9 ± 0.1 | 1.2 ± 0.0 | 2.7 ± 0.0 | 0.954 / 0.938 | 0.032 / 0.025 | 14.9 % |
| top, second or skip \| top or second, plus the displaced ranker's top or second | 21.3 ± 0.9 | 91.7 ± 1.1 (1122) | 588 ± 55 | 37.9 ± 0.3 | 1358 ± 103 | 6.9 ± 0.1 | 1.2 ± 0.0 | 2.7 ± 0.0 | 0.954 / 0.938 | 0.032 / 0.025 | 14.8 % |
| true own clusters \| top | 21.7 ± 1.1 | 91.5 ± 1.1 (882) | 626 ± 60 | 38.1 ± 0.3 | 1394 ± 106 | 7.1 ± 0.1 | 1.2 ± 0.0 | 2.7 ± 0.0 | 0.982 / 0.961 | 0.000 / 0.042 | 20.0 % |
| true own clusters \| top or second | 21.0 ± 0.9 | 88.7 ± 1.1 (697) | 553 ± 49 | 37.2 ± 0.3 | 1217 ± 93 | 7.0 ± 0.1 | 1.2 ± 0.0 | 2.6 ± 0.0 | 0.982 / 0.964 | 0.000 / 0.039 | 18.1 % |
| true own clusters \| top or skip | 21.0 ± 0.9 | 90.5 ± 1.1 (707) | 371 ± 35 | 37.7 ± 0.3 | 938 ± 81 | 6.9 ± 0.1 | 1.2 ± 0.0 | 2.6 ± 0.0 | 0.982 / 0.952 | 0.000 / 0.026 | 16.4 % |
| true own clusters \| top, second or skip | 20.2 ± 0.8 | 88.8 ± 1.1 (685) | 363 ± 33 | 37.2 ± 0.3 | 876 ± 76 | 6.8 ± 0.1 | 1.2 ± 0.0 | 2.6 ± 0.0 | 0.982 / 0.956 | 0.000 / 0.027 | 15.5 % |
| true own clusters \| true own clusters | 19.5 ± 0.6 | 86.7 ± 1.0 (572) | 241 ± 18 | 36.7 ± 0.3 | 534 ± 48 | 6.9 ± 0.1 | 1.2 ± 0.0 | 2.5 ± 0.0 | 0.982 / 0.975 | 0.000 / 0.000 | 16.5 % |
| true own clusters \| top or second, plus the displaced ranker's top | 20.8 ± 0.9 | 88.7 ± 1.1 (680) | 352 ± 31 | 37.1 ± 0.3 | 856 ± 67 | 6.8 ± 0.1 | 1.2 ± 0.0 | 2.6 ± 0.0 | 0.982 / 0.957 | 0.000 / 0.025 | 15.7 % |
| true own clusters \| top or second, plus the displaced ranker's top or second | 20.7 ± 0.8 | 88.9 ± 1.1 (680) | 352 ± 31 | 37.1 ± 0.3 | 858 ± 68 | 6.8 ± 0.1 | 1.2 ± 0.0 | 2.6 ± 0.0 | 0.982 / 0.957 | 0.000 / 0.024 | 15.6 % |
| today, stored candidates | 21.9 ± 1.0 | 92.1 ± 1.2 (1194) | 554 ± 54 | 38.2 ± 0.3 | 1372 ± 106 | 6.9 ± 0.1 | 1.2 ± 0.0 | 2.7 ± 0.0 |  | |  |
| inner top or second, plus the displaced ranker's top: as reported earlier | 22.3 ± 1.2 | 92.0 ± 1.1 (1155) | 560 ± 52 | 38.1 ± 0.3 | 1317 ± 113 | 6.9 ± 0.1 | 1.2 ± 0.0 | 2.7 ± 0.0 |  | |  |
| inner top or second, plus the displaced ranker's top or second: as reported earlier | 22.2 ± 1.2 | 92.1 ± 1.1 (1142) | 558 ± 51 | 38.1 ± 0.3 | 1324 ± 114 | 6.9 ± 0.1 | 1.2 ± 0.0 | 2.7 ± 0.0 |  | |  |
| inner top, plus the displaced ranker's top (t_d 0.3, P_d 30): as reported earlier | 23.6 ± 1.2 | 94.9 ± 1.2 (1568) | 543 ± 49 | 39.1 ± 0.3 | 1259 ± 103 | 6.9 ± 0.1 | 1.2 ± 0.0 | 2.7 ± 0.0 |  | |  |
| inner top, plus the displaced ranker's top (t_d 0.3, P_d 30): displaced on the broken-line candidates | 23.7 ± 1.2 | 95.0 ± 1.2 (1649) | 537 ± 51 | 39.2 ± 0.3 | 1268 ± 103 | 6.9 ± 0.1 | 1.2 ± 0.0 | 2.7 ± 0.0 |  | |  |
| top \| top or second, plus the displaced ranker's top \| price 200 (secondary) | 22.4 ± 1.2 | 91.8 ± 1.1 (1112) | 588 ± 58 | 38.1 ± 0.3 | 1357 ± 113 | 6.9 ± 0.1 | 1.2 ± 0.0 | 2.7 ± 0.0 |  | |  |
| top \| top or second, plus the displaced ranker's top or second \| price 200 (secondary) | 22.4 ± 1.2 | 92.0 ± 1.1 (1105) | 588 ± 59 | 38.1 ± 0.3 | 1358 ± 115 | 6.9 ± 0.1 | 1.2 ± 0.0 | 2.7 ± 0.0 |  | |  |
| top or second \| top or second, plus the displaced ranker's top \| price 200 (secondary) | 22.0 ± 0.9 | 92.3 ± 1.1 (1309) | 656 ± 68 | 38.2 ± 0.3 | 1482 ± 115 | 6.9 ± 0.1 | 1.2 ± 0.0 | 2.7 ± 0.0 |  | |  |
| top or second \| top or second, plus the displaced ranker's top or second \| price 200 (secondary) | 22.0 ± 0.9 | 92.4 ± 1.1 (1296) | 655 ± 68 | 38.3 ± 0.3 | 1486 ± 116 | 6.9 ± 0.1 | 1.2 ± 0.0 | 2.7 ± 0.0 |  | |  |
| top or skip \| true own clusters \| price 50 (secondary) | 19.6 ± 0.7 | 87.6 ± 1.0 (653) | 297 ± 28 | 37.0 ± 0.3 | 833 ± 92 | 6.9 ± 0.1 | 1.2 ± 0.0 | 2.5 ± 0.0 |  | |  |
| top or skip \| top or second, plus the displaced ranker's top \| price 50 (secondary) | 21.1 ± 0.9 | 90.2 ± 1.1 (861) | 477 ± 42 | 37.5 ± 0.3 | 1148 ± 89 | 6.8 ± 0.1 | 1.2 ± 0.0 | 2.6 ± 0.0 |  | |  |
| top or skip \| top or second, plus the displaced ranker's top or second \| price 50 (secondary) | 21.1 ± 0.9 | 90.4 ± 1.1 (866) | 472 ± 42 | 37.5 ± 0.3 | 1151 ± 91 | 6.8 ± 0.1 | 1.2 ± 0.0 | 2.6 ± 0.0 |  | |  |
| top, second or skip \| top or second \| price 200 (secondary) | 21.9 ± 1.0 | 91.6 ± 1.2 (1225) | 791 ± 70 | 38.0 ± 0.3 | 1643 ± 108 | 7.0 ± 0.1 | 1.2 ± 0.0 | 2.7 ± 0.0 |  | |  |

**Changes against today's pairing, combined test, paired errors** (b/c d0 / prompt z0 core / prompt z0 95 % / displaced d0 / prompt d0 / 1/R / φ0 / tan λ)

| outer option \| inner option | change |
|---|---|
| top \| top | +1.8 ± 0.7 / +2.5 ± 0.4 / +480 ± 83 / +312 ± 39 / +0.8 ± 0.1 / +0.3 ± 0.0 / +0.04 ± 0.00 / +0.09 ± 0.01 |
| top \| top or second | +0.8 ± 0.5 / -0.2 ± 0.2 / -42 ± 46 / +281 ± 33 / -0.1 ± 0.1 / +0.2 ± 0.0 / +0.00 ± 0.00 / +0.01 ± 0.01 |
| top \| top or skip | +1.0 ± 0.4 / +1.5 ± 0.4 / +11 ± 28 / +9 ± 17 / +0.7 ± 0.1 / +0.0 ± 0.0 / +0.02 ± 0.00 / +0.04 ± 0.01 |
| top \| true own clusters | -1.0 ± 0.5 / -2.6 ± 0.4 / -458 ± 68 / -212 ± 33 / -0.7 ± 0.1 / +0.1 ± 0.0 / -0.01 ± 0.00 / -0.06 ± 0.01 |
| top \| top or second, plus the displaced ranker's top | +0.6 ± 0.5 / -0.1 ± 0.2 / -31 ± 38 / +3 ± 18 / -0.1 ± 0.1 / +0.0 ± 0.0 / -0.00 ± 0.00 / +0.00 ± 0.01 |
| top \| top or second, plus the displaced ranker's top or second | +0.5 ± 0.5 / -0.0 ± 0.2 / -34 ± 37 / +3 ± 18 / -0.0 ± 0.1 / +0.0 ± 0.0 / -0.00 ± 0.00 / +0.00 ± 0.01 |
| top or second \| top | +1.6 ± 0.9 / +3.0 ± 0.5 / +767 ± 135 / +340 ± 50 / +1.0 ± 0.1 / +0.3 ± 0.0 / +0.04 ± 0.00 / +0.10 ± 0.01 |
| top or second \| top or second | +0.5 ± 0.6 / +0.3 ± 0.3 / +215 ± 94 / +305 ± 43 / +0.1 ± 0.1 / +0.2 ± 0.0 / +0.01 ± 0.00 / +0.03 ± 0.01 |
| top or second \| top or skip | +0.5 ± 0.6 / +2.2 ± 0.5 / +213 ± 80 / +36 ± 27 / +0.8 ± 0.1 / +0.1 ± 0.0 / +0.02 ± 0.00 / +0.05 ± 0.01 |
| top or second \| top, second or skip | -0.5 ± 0.5 / +0.5 ± 0.3 / +175 ± 81 / +34 ± 22 / +0.1 ± 0.1 / +0.0 ± 0.0 / +0.00 ± 0.00 / +0.02 ± 0.01 |
| top or second \| true own clusters | -1.3 ± 0.6 / -1.3 ± 0.5 / -249 ± 66 / -201 ± 32 / -0.1 ± 0.1 / +0.1 ± 0.0 / +0.00 ± 0.00 / -0.02 ± 0.01 |
| top or second \| top or second, plus the displaced ranker's top | +0.0 ± 0.5 / +0.5 ± 0.3 / +195 ± 92 / +47 ± 26 / +0.1 ± 0.1 / +0.0 ± 0.0 / +0.00 ± 0.00 / +0.02 ± 0.01 |
| top or second \| top or second, plus the displaced ranker's top or second | -0.1 ± 0.5 / +0.6 ± 0.3 / +188 ± 92 / +40 ± 26 / +0.1 ± 0.1 / +0.0 ± 0.0 / +0.00 ± 0.00 / +0.03 ± 0.01 |
| top or skip \| top | +0.7 ± 0.6 / +0.3 ± 0.5 / -57 ± 65 / +200 ± 38 / +0.2 ± 0.1 / +0.2 ± 0.0 / +0.01 ± 0.00 / +0.02 ± 0.01 |
| top or skip \| top or second | -0.7 ± 0.5 / -2.3 ± 0.3 / -332 ± 60 / +158 ± 33 / -0.7 ± 0.1 / +0.1 ± 0.0 / -0.01 ± 0.00 / -0.06 ± 0.01 |
| top or skip \| top or skip | -0.4 ± 0.5 / -0.7 ± 0.4 / -354 ± 58 / -51 ± 25 / -0.0 ± 0.1 / -0.0 ± 0.0 / -0.00 ± 0.00 / -0.03 ± 0.01 |
| top or skip \| top, second or skip | -1.1 ± 0.5 / -2.5 ± 0.3 / -370 ± 57 / -55 ± 20 / -0.7 ± 0.1 / -0.1 ± 0.0 / -0.02 ± 0.00 / -0.08 ± 0.01 |
| top or skip \| true own clusters | -2.0 ± 0.6 / -4.5 ± 0.4 / -548 ± 71 / -248 ± 35 / -1.2 ± 0.1 / +0.0 ± 0.0 / -0.03 ± 0.00 / -0.12 ± 0.01 |
| top or skip \| top or second, plus the displaced ranker's top | -0.7 ± 0.5 / -2.2 ± 0.3 / -363 ± 62 / -52 ± 25 / -0.8 ± 0.1 / -0.1 ± 0.0 / -0.02 ± 0.00 / -0.07 ± 0.01 |
| top or skip \| top or second, plus the displaced ranker's top or second | -0.8 ± 0.5 / -2.0 ± 0.3 / -367 ± 61 / -49 ± 25 / -0.7 ± 0.1 / -0.1 ± 0.0 / -0.02 ± 0.00 / -0.07 ± 0.01 |
| top, second or skip \| top | +1.1 ± 0.8 / +2.1 ± 0.5 / +574 ± 138 / +271 ± 49 / +0.6 ± 0.1 / +0.2 ± 0.0 / +0.02 ± 0.00 / +0.06 ± 0.01 |
| top, second or skip \| top or second | -0.0 ± 0.6 / -0.6 ± 0.4 / +57 ± 82 / +229 ± 38 / -0.3 ± 0.1 / +0.1 ± 0.0 / -0.00 ± 0.00 / -0.00 ± 0.01 |
| top, second or skip \| top or skip | +0.1 ± 0.7 / +0.9 ± 0.5 / -36 ± 71 / +6 ± 30 / +0.3 ± 0.1 / +0.0 ± 0.0 / +0.01 ± 0.00 / +0.02 ± 0.01 |
| top, second or skip \| top, second or skip | -0.9 ± 0.6 / -0.8 ± 0.4 / -94 ± 66 / +20 ± 25 / -0.3 ± 0.1 / -0.0 ± 0.0 / -0.01 ± 0.00 / -0.02 ± 0.01 |
| top, second or skip \| true own clusters | -1.8 ± 0.6 / -1.7 ± 0.5 / -275 ± 67 / -226 ± 34 / -0.3 ± 0.1 / +0.1 ± 0.0 / -0.00 ± 0.00 / -0.04 ± 0.01 |
| top, second or skip \| top or second, plus the displaced ranker's top | -0.3 ± 0.6 / -0.5 ± 0.4 / -52 ± 73 / +32 ± 28 / -0.3 ± 0.1 / -0.0 ± 0.0 / -0.01 ± 0.00 / -0.01 ± 0.01 |
| top, second or skip \| top or second, plus the displaced ranker's top or second | -0.5 ± 0.6 / -0.4 ± 0.4 / -72 ± 71 / +34 ± 28 / -0.3 ± 0.1 / -0.0 ± 0.0 / -0.01 ± 0.00 / -0.01 ± 0.01 |
| true own clusters \| top | -0.1 ± 0.6 / -0.6 ± 0.5 / -313 ± 69 / +72 ± 39 / -0.1 ± 0.1 / +0.2 ± 0.0 / +0.01 ± 0.00 / -0.01 ± 0.01 |
| true own clusters \| top or second | -0.9 ± 0.6 / -3.5 ± 0.4 / -497 ± 73 / -1 ± 35 / -1.0 ± 0.1 / +0.1 ± 0.0 / -0.02 ± 0.00 / -0.10 ± 0.01 |
| true own clusters \| top or skip | -0.9 ± 0.6 / -1.6 ± 0.4 / -487 ± 70 / -184 ± 36 / -0.5 ± 0.1 / -0.0 ± 0.0 / -0.01 ± 0.00 / -0.07 ± 0.01 |
| true own clusters \| top, second or skip | -1.6 ± 0.5 / -3.3 ± 0.4 / -509 ± 71 / -191 ± 34 / -1.0 ± 0.1 / -0.1 ± 0.0 / -0.03 ± 0.00 / -0.11 ± 0.01 |
| true own clusters \| true own clusters | -2.3 ± 0.7 / -5.5 ± 0.5 / -622 ± 76 / -314 ± 42 / -1.5 ± 0.1 / +0.0 ± 0.0 / -0.03 ± 0.00 / -0.15 ± 0.01 |
| true own clusters \| top or second, plus the displaced ranker's top | -1.0 ± 0.6 / -3.4 ± 0.4 / -514 ± 73 / -202 ± 35 / -1.1 ± 0.1 / -0.0 ± 0.0 / -0.03 ± 0.00 / -0.11 ± 0.01 |
| true own clusters \| top or second, plus the displaced ranker's top or second | -1.1 ± 0.6 / -3.3 ± 0.4 / -514 ± 73 / -202 ± 35 / -1.1 ± 0.1 / -0.1 ± 0.0 / -0.03 ± 0.00 / -0.10 ± 0.01 |
| today, stored candidates | -0.0 ± 0.0 / +0.0 ± 0.0 / +0 ± 0 / +0 ± 0 / +0.0 ± 0.0 / +0.0 ± 0.0 / +0.00 ± 0.00 / -0.00 ± 0.00 |
| inner top or second, plus the displaced ranker's top: as reported earlier | +0.5 ± 0.5 / -0.1 ± 0.2 / -39 ± 40 / +5 ± 19 / -0.1 ± 0.1 / +0.0 ± 0.0 / -0.00 ± 0.00 / -0.00 ± 0.01 |
| inner top or second, plus the displaced ranker's top or second: as reported earlier | +0.4 ± 0.5 / -0.1 ± 0.2 / -52 ± 37 / +4 ± 19 / -0.1 ± 0.1 / +0.0 ± 0.0 / -0.00 ± 0.00 / +0.00 ± 0.01 |
| inner top, plus the displaced ranker's top (t_d 0.3, P_d 30): as reported earlier | +1.8 ± 0.7 / +2.7 ± 0.4 / +374 ± 60 / -12 ± 23 / +0.9 ± 0.1 / +0.0 ± 0.0 / +0.02 ± 0.00 / +0.06 ± 0.01 |
| inner top, plus the displaced ranker's top (t_d 0.3, P_d 30): displaced on the broken-line candidates | +1.8 ± 0.6 / +2.9 ± 0.4 / +455 ± 65 / -17 ± 24 / +1.0 ± 0.1 / +0.1 ± 0.0 / +0.02 ± 0.00 / +0.06 ± 0.01 |
| top \| top or second, plus the displaced ranker's top \| price 200 (secondary) | +0.6 ± 0.5 / -0.3 ± 0.2 / -82 ± 41 / +33 ± 24 / -0.1 ± 0.1 / +0.1 ± 0.0 / -0.00 ± 0.00 / -0.00 ± 0.01 |
| top \| top or second, plus the displaced ranker's top or second \| price 200 (secondary) | +0.5 ± 0.5 / -0.2 ± 0.2 / -89 ± 40 / +34 ± 24 / -0.1 ± 0.1 / +0.1 ± 0.0 / -0.00 ± 0.00 / +0.00 ± 0.01 |
| top or second \| top or second, plus the displaced ranker's top \| price 200 (secondary) | +0.2 ± 0.6 / +0.2 ± 0.3 / +114 ± 93 / +102 ± 31 / +0.0 ± 0.1 / +0.1 ± 0.0 / +0.00 ± 0.00 / +0.02 ± 0.01 |
| top or second \| top or second, plus the displaced ranker's top or second \| price 200 (secondary) | +0.1 ± 0.6 / +0.2 ± 0.4 / +101 ± 93 / +100 ± 31 / +0.1 ± 0.1 / +0.1 ± 0.0 / +0.00 ± 0.00 / +0.02 ± 0.01 |
| top or skip \| true own clusters \| price 50 (secondary) | -2.2 ± 0.6 / -4.5 ± 0.5 / -541 ± 71 / -257 ± 35 / -1.2 ± 0.1 / -0.0 ± 0.0 / -0.03 ± 0.00 / -0.12 ± 0.01 |
| top or skip \| top or second, plus the displaced ranker's top \| price 50 (secondary) | -0.7 ± 0.5 / -2.0 ± 0.3 / -333 ± 62 / -78 ± 28 / -0.7 ± 0.1 / -0.1 ± 0.0 / -0.02 ± 0.00 / -0.06 ± 0.01 |
| top or skip \| top or second, plus the displaced ranker's top or second \| price 50 (secondary) | -0.8 ± 0.6 / -1.8 ± 0.3 / -328 ± 61 / -82 ± 28 / -0.7 ± 0.1 / -0.1 ± 0.0 / -0.02 ± 0.00 / -0.06 ± 0.01 |
| top, second or skip \| top or second \| price 200 (secondary) | +0.1 ± 0.6 / -0.5 ± 0.4 / +31 ± 80 / +237 ± 39 / -0.2 ± 0.1 / +0.1 ± 0.0 / +0.00 ± 0.00 / +0.00 ± 0.01 |

### The loss from the outer top choice [M]

**The loss from the outer top choice, combined test** (outer top minus the other outer option, same inner option; ± paired error; positive = outer top is worse), µm

| inner option | outer option compared | prompt z0 core | prompt z0 95 % | prompt d0 | b/c d0 | displaced d0 | displaced not b/c d0 |
|---|---|---|---|---|---|---|---|
| top (1) | true own clusters | +3.2 ± 0.4 | +793 ± 96 | +1.0 ± 0.1 | +1.9 ± 0.6 | +240 ± 41 | +505 ± 76 |
| top (1) | top or second (4) | -0.4 ± 0.3 | -287 ± 97 | -0.1 ± 0.1 | +0.1 ± 0.7 | -28 ± 33 | -56 ± 51 |
| top (1) | top or skip (4) | +2.2 ± 0.3 | +538 ± 70 | +0.6 ± 0.1 | +1.1 ± 0.5 | +112 ± 30 | +218 ± 56 |
| top (1) | top, second or skip (9) | +0.5 ± 0.4 | -94 ± 109 | +0.3 ± 0.1 | +0.6 ± 0.8 | +40 ± 36 | +116 ± 64 |
| top or second (4) | true own clusters | +3.3 ± 0.3 | +455 ± 55 | +0.9 ± 0.1 | +1.7 ± 0.6 | +283 ± 39 | +484 ± 73 |
| top or second (4) | top or second (4) | -0.5 ± 0.3 | -256 ± 79 | -0.2 ± 0.1 | +0.3 ± 0.6 | -24 ± 30 | -121 ± 50 |
| top or second (4) | top or skip (4) | +2.0 ± 0.3 | +291 ± 40 | +0.5 ± 0.1 | +1.5 ± 0.5 | +124 ± 30 | +178 ± 55 |
| top or second (4) | top, second or skip (9) | +0.3 ± 0.3 | -99 ± 69 | +0.2 ± 0.1 | +0.8 ± 0.6 | +52 ± 36 | +64 ± 58 |
| top or skip (4) | true own clusters | +3.1 ± 0.4 | +498 ± 69 | +1.1 ± 0.1 | +1.9 ± 0.6 | +192 ± 34 | +425 ± 72 |
| top or skip (4) | top or second (4) | -0.7 ± 0.3 | -202 ± 77 | -0.1 ± 0.1 | +0.5 ± 0.5 | -27 ± 21 | -93 ± 46 |
| top or skip (4) | top or skip (4) | +2.2 ± 0.3 | +365 ± 56 | +0.7 ± 0.1 | +1.5 ± 0.4 | +60 ± 22 | +105 ± 48 |
| top or skip (4) | top, second or skip (9) | +0.6 ± 0.4 | +47 ± 67 | +0.3 ± 0.1 | +0.9 ± 0.6 | +3 ± 26 | -35 ± 58 |
| top, second or skip (9) | true own clusters | +3.3 ± 0.4 | +509 ± 71 | +1.0 ± 0.1 | +1.6 ± 0.5 | +191 ± 34 | +496 ± 71 |
| top, second or skip (9) | top or second (4) | -0.5 ± 0.3 | -175 ± 81 | -0.1 ± 0.1 | +0.5 ± 0.5 | -34 ± 22 | -80 ± 46 |
| top, second or skip (9) | top or skip (4) | +2.5 ± 0.3 | +370 ± 57 | +0.7 ± 0.1 | +1.1 ± 0.5 | +55 ± 20 | +141 ± 43 |
| top, second or skip (9) | top, second or skip (9) | +0.8 ± 0.4 | +94 ± 66 | +0.3 ± 0.1 | +0.9 ± 0.6 | -20 ± 25 | -17 ± 52 |
| true own clusters | true own clusters | +2.9 ± 0.3 | +164 ± 16 | +0.8 ± 0.1 | +1.3 ± 0.4 | +102 ± 19 | +405 ± 72 |
| true own clusters | top or second (4) | -1.3 ± 0.3 | -209 ± 40 | -0.5 ± 0.1 | +0.3 ± 0.4 | -11 ± 12 | -49 ± 33 |
| true own clusters | top or skip (4) | +1.8 ± 0.2 | +90 ± 12 | +0.5 ± 0.1 | +1.0 ± 0.3 | +37 ± 11 | +88 ± 35 |
| true own clusters | top, second or skip (9) | -0.9 ± 0.3 | -183 ± 37 | -0.4 ± 0.1 | +0.8 ± 0.4 | +14 ± 14 | -14 ± 41 |
| top or second, plus the displaced ranker's top (5) | true own clusters | +3.3 ± 0.3 | +483 ± 61 | +1.0 ± 0.1 | +1.6 ± 0.6 | +205 ± 33 | +468 ± 73 |
| top or second, plus the displaced ranker's top (5) | top or second (4) | -0.6 ± 0.3 | -226 ± 83 | -0.2 ± 0.1 | +0.5 ± 0.6 | -44 ± 24 | -89 ± 45 |
| top or second, plus the displaced ranker's top (5) | top or skip (4) | +2.0 ± 0.2 | +333 ± 48 | +0.7 ± 0.1 | +1.2 ± 0.5 | +54 ± 22 | +117 ± 44 |
| top or second, plus the displaced ranker's top (5) | top, second or skip (9) | +0.4 ± 0.3 | +21 ± 62 | +0.2 ± 0.1 | +0.9 ± 0.7 | -30 ± 27 | -27 ± 52 |
| top or second, plus the displaced ranker's top or second (8) | true own clusters | +3.3 ± 0.3 | +480 ± 64 | +1.0 ± 0.1 | +1.7 ± 0.6 | +205 ± 32 | +473 ± 76 |
| top or second, plus the displaced ranker's top or second (8) | top or second (4) | -0.6 ± 0.3 | -222 ± 84 | -0.2 ± 0.1 | +0.6 ± 0.6 | -37 ± 23 | -89 ± 47 |
| top or second, plus the displaced ranker's top or second (8) | top or skip (4) | +2.0 ± 0.3 | +333 ± 51 | +0.7 ± 0.1 | +1.3 ± 0.5 | +53 ± 22 | +113 ± 45 |
| top or second, plus the displaced ranker's top or second (8) | top, second or skip (9) | +0.4 ± 0.4 | +38 ± 61 | +0.3 ± 0.1 | +1.0 ± 0.7 | -31 ± 27 | -27 ± 53 |

### Against the declared rule [M]

**The declared rule** (combined test): better than today's pairing on one of b/c d0, prompt z0 core, prompt z0 95 %, displaced d0, prompt d0 by more than 2 paired errors, and not worse by more than 2 on any of them (true-own-cluster ceilings excluded)

| outer option \| inner option | better beyond 2 errors | worse beyond 2 errors | changes the recommendation |
|---|---|---|---|
| top \| top | — | b/c d0 core, prompt z0 core, prompt z0 95 %, displaced d0 core, prompt d0 core | no |
| top \| top or second | — | displaced d0 core | no |
| top \| top or skip | — | b/c d0 core, prompt z0 core, prompt d0 core | no |
| top \| top or second, plus the displaced ranker's top | — | — | no |
| top \| top or second, plus the displaced ranker's top or second | — | — | no |
| top or second \| top | — | prompt z0 core, prompt z0 95 %, displaced d0 core, prompt d0 core | no |
| top or second \| top or second | — | prompt z0 95 %, displaced d0 core | no |
| top or second \| top or skip | — | prompt z0 core, prompt z0 95 %, prompt d0 core | no |
| top or second \| top, second or skip | — | prompt z0 95 % | no |
| top or second \| top or second, plus the displaced ranker's top | — | prompt z0 95 % | no |
| top or second \| top or second, plus the displaced ranker's top or second | — | prompt z0 95 % | no |
| top or skip \| top | — | displaced d0 core | no |
| top or skip \| top or second | prompt z0 core, prompt z0 95 %, prompt d0 core | displaced d0 core | no |
| top or skip \| top or skip | prompt z0 95 %, displaced d0 core | — | **yes** |
| top or skip \| top, second or skip | b/c d0 core, prompt z0 core, prompt z0 95 %, displaced d0 core, prompt d0 core | — | **yes** |
| top or skip \| top or second, plus the displaced ranker's top | prompt z0 core, prompt z0 95 %, displaced d0 core, prompt d0 core | — | **yes** |
| top or skip \| top or second, plus the displaced ranker's top or second | prompt z0 core, prompt z0 95 %, prompt d0 core | — | **yes** |
| top, second or skip \| top | — | prompt z0 core, prompt z0 95 %, displaced d0 core, prompt d0 core | no |
| top, second or skip \| top or second | prompt d0 core | displaced d0 core | no |
| top, second or skip \| top or skip | — | prompt d0 core | no |
| top, second or skip \| top, second or skip | prompt z0 core, prompt d0 core | — | **yes** |
| top, second or skip \| top or second, plus the displaced ranker's top | prompt d0 core | — | **yes** |
| top, second or skip \| top or second, plus the displaced ranker's top or second | prompt d0 core | — | **yes** |

(23 pairings × 5 columns = 115 tests.)

### Secondary: one price per pairing, tuned on validation [M]

**Secondary (declared): one price per pairing tuned on validation** (grid 30 / 50 / 100 / 200; admissible within +0.1 µm and 1.05 × of the same pairing at 100)

| outer option \| inner option | picked price (admissible) | test: change against the same pairing at 100: b/c d0 / prompt z0 / 95 % / displaced d0 |
|---|---|---|
| top \| top or skip | 100 (100, 200) | (the primary) |
| top \| top, second or skip | 100 (100, 200) | (the primary) |
| top \| top or second, plus the displaced ranker's top | 200 (100, 200) | +0.0 / -0.2 / -51 / +31 |
| top \| top or second, plus the displaced ranker's top or second | 200 (100, 200) | +0.0 / -0.2 / -55 / +30 |
| top or second \| top or skip | 100 (100, 200) | (the primary) |
| top or second \| top, second or skip | 100 (100, 200) | (the primary) |
| top or second \| top or second, plus the displaced ranker's top | 200 (100, 200) | +0.1 / -0.3 / -81 / +55 |
| top or second \| top or second, plus the displaced ranker's top or second | 200 (100, 200) | +0.2 / -0.3 / -87 / +60 |
| top or skip \| top | 100 (100, 30, 50) | (the primary) |
| top or skip \| top or second | 100 (100, 50) | (the primary) |
| top or skip \| top or skip | 100 (100) | (the primary) |
| top or skip \| top, second or skip | 100 (100) | (the primary) |
| top or skip \| true own clusters | 50 (100, 30, 50) | -0.2 / -0.0 / +7 / -9 |
| top or skip \| top or second, plus the displaced ranker's top | 50 (100, 50) | -0.1 / +0.2 / +30 / -26 |
| top or skip \| top or second, plus the displaced ranker's top or second | 50 (100, 50) | -0.0 / +0.2 / +39 / -33 |
| top, second or skip \| top | 100 (100) | (the primary) |
| top, second or skip \| top or second | 200 (100, 200) | +0.1 / +0.0 / -26 / +8 |
| top, second or skip \| top or skip | 100 (100) | (the primary) |
| top, second or skip \| top, second or skip | 100 (100, 200) | (the primary) |
| top, second or skip \| true own clusters | 100 (100) | (the primary) |
| top, second or skip \| top or second, plus the displaced ranker's top | 100 (100, 200) | (the primary) |
| top, second or skip \| top or second, plus the displaced ranker's top or second | 100 (100, 200) | (the primary) |
| true own clusters \| top or skip | 100 (100, 200) | (the primary) |
| true own clusters \| top, second or skip | 100 (100, 200) | (the primary) |
| true own clusters \| top or second, plus the displaced ranker's top | 100 (100, 200) | (the primary) |
| true own clusters \| top or second, plus the displaced ranker's top or second | 100 (100, 200) | (the primary) |

### Cost per pairing [E]

**Cost per unit (2 pipelines) [E]** (largest pattern k = 8; every outer combination its own step-1 fit, projection, fetch, step-2 forests and inner fits)

| outer option \| inner option | fits per track | DSPs (step-1 + projection + final fits and χ²) | LUTs (fetch + forests + fit logic) | final-choice levels | cluster-store read copies |
|---|---|---|---|---|---|
| top \| top | 1 | 280 | 261k | 0 | 1 |
| top \| top or second | 4 | 816 | 264k | 2 | 1 |
| top \| top or skip | 4 | 2,100 | 264k | 2 | 1 |
| top \| top, second or skip | 9 | 2,340 | 266k | 4 | 1 |
| top \| top or second, plus the displaced ranker's top | 5 | 1,520 | 340k | 3 | 1 |
| top \| top or second, plus the displaced ranker's top or second | 8 | 1,512 | 340k | 3 | 1 |
| top or second \| top | 4 | 3,296 | 1,044k | 2 | 4 |
| top or second \| top or second | 16 | 3,264 | 1,056k | 4 | 4 |
| top or second \| top or skip | 16 | 8,400 | 1,056k | 4 | 4 |
| top or second \| top, second or skip | 36 | 9,360 | 1,064k | 6 | 4 |
| top or second \| top or second, plus the displaced ranker's top | 20 | 6,080 | 1,360k | 5 | 4 |
| top or second \| top or second, plus the displaced ranker's top or second | 32 | 6,048 | 1,360k | 5 | 4 |
| top or skip \| top | 4 | 3,296 | 1,044k | 2 | 4 |
| top or skip \| top or second | 16 | 3,264 | 1,056k | 4 | 4 |
| top or skip \| top or skip | 16 | 8,400 | 1,056k | 4 | 4 |
| top or skip \| top, second or skip | 36 | 9,360 | 1,064k | 6 | 4 |
| top or skip \| top or second, plus the displaced ranker's top | 20 | 6,080 | 1,360k | 5 | 4 |
| top or skip \| top or second, plus the displaced ranker's top or second | 32 | 6,048 | 1,360k | 5 | 4 |
| top, second or skip \| top | 9 | 7,416 | 2,349k | 4 | 9 |
| top, second or skip \| top or second | 36 | 7,344 | 2,376k | 6 | 9 |
| top, second or skip \| top or skip | 36 | 18,900 | 2,376k | 6 | 9 |
| top, second or skip \| top, second or skip | 81 | 21,060 | 2,394k | 7 | 9 |
| top, second or skip \| top or second, plus the displaced ranker's top | 45 | 13,680 | 3,060k | 6 | 9 |
| top, second or skip \| top or second, plus the displaced ranker's top or second | 72 | 13,608 | 3,060k | 7 | 9 |

- **How the DSPs are counted:** every outer combination's step-1 fit (20 per pipeline), projection update (40) and its
  own inner fits and χ². Per pipeline the inner fits and χ² cost:
  - inner "top, second or skip": 1,110;
  - inner "top or skip": about 990 (the same four surface patterns; with four fully separate patterns, n² + n each,
    it would be 1,128);
  - inner "top or second": 348;
  - the two displaced-ranker options: 700 and 696;
  - a lone fit: 80.
  Nothing is shared across outer combinations (different step-1 tracks, different candidates).
- **How the LUTs are counted:** the fetch (60k per unit) and the step-2 forests (196k; +72k displaced) per outer
  combination, plus fit logic.
- **Today's pairing shows 2,340 DSPs here** because the step-1 fit and projection are included; the final tables'
  2,220 is the final stage alone.

### Units per board [E, against the final tables]

- **Outer "top or skip" or "top or second" (4 outer combinations):** the step-2 forests, the fetch and the cluster-store
  read copies grow 4 ×. With inner "top, second or skip", the recommended unit goes from 745-887k LUTs and 3,361-3,733
  DSPs to about 1.5-1.7M LUTs and 10-11k DSPs:
  - VP1802: 1 unit per board instead of 3;
  - VU13P: none (its 70 % LUT guide is 1.21M).
- **Outer "top, second or skip" (9 outer combinations):** 9 ×. About 2.9-3.0M LUTs and 22k DSPs per unit; neither device
  holds one unit.
- **Inner-only changes** (outer "top"):
  - inner "top or skip" saves about 240 DSPs and 2k LUTs per unit against today, and about 3 clocks (a 2-level final
    choice instead of 4, and no second-best selection). Units per board unchanged;
  - the two displaced-ranker options save about 820 DSPs and add 72k LUTs. Units per board unchanged.
- **Not counted:** the store's read copies (UltraRAM) and the timing of 4 or 9 parallel step-2 instances. A final
  choice over 36 combinations needs 6 comparison levels, over 81 needs 7, against today's 4.

### Choices for the physicist (each with the alternative)

1. **Outer "top or skip": pursue it.** It is the largest measured gain since the broken-line fit (prompt z0 −2.5 µm,
   95 % width −370 µm, displaced d0 −55 µm), but in the measured form it needs 4 × the step-2 hardware.
   - **Next study:** outer skip in the final fit only, keeping today's inner candidates. It costs more final fits
     (about 4 × the inner fit DSPs, or less with inner "top or second") and no extra forests, fetch or store copies.
     It needs a pre-declaration and new fits, about 15 minutes of jobs. (Done 09:45-10:30 CST: the section above.)
   - **Alternative:** accept 1 unit per VP1802 for the measured form.
2. **Keep today's pairing until then** (the buildable baseline), or switch the inner option to "top or skip". The
   switch keeps the displaced d0 and the tails for about 240 fewer DSPs, but costs +1.5 ± 0.4 µm of prompt z0 core and
   +1.0 ± 0.4 µm of b/c-daughter d0. Not recommended.
3. **Outer "top, second or skip" pairings** pass the rule at the 2-error edge (prompt z0 −0.8 ± 0.4, prompt d0
   −0.3 ± 0.1) for 9 × the step-2 hardware. Outer "top or skip" dominates them.
4. **Retrain the displaced forests on the broken-line chain's candidates** (the correction above), about 30 minutes of
   jobs with the re-tuning and the test of those two studies. The measured effect of the slip is within the errors.
5. **The secondary price** (one per pairing, tuned on validation):
   - it took 200 for the two displaced-ranker options with outer "top" (−51 to −55 µm of 95 % width, −0.2 µm prompt z0,
     +30 µm displaced d0);
   - it took 50 for those options with outer "top or skip" (−26 to −33 µm displaced d0, +0.2 µm prompt z0);
   - it kept 100 elsewhere.
6. **The true-own-cluster ceilings** use the own cluster only where it is among the candidates (outer slots; inner slots
   of that outer combination). They are selection ceilings, not detector ceilings.

### Deviations from the plan

- **Minor, documented:**
  - **The candidate rebuild.** The plan said the candidates would be rebuilt from the stored superset tables (OT-only
    window). That missed about 2 % of the candidates, so it was replaced, before any matrix number, by the exact
    `partb.cands` logic reading the nano files.
  - **The superseded Part 1 outputs.** Part 1 was first computed with truth categories from the regression chain's
    candidates (the slip above). It was redone; the first outputs are kept, renamed
    `..._superseded_regression-chain-truth.json`.
  - **The plan's time span** was first written as 07:13-07:30 and corrected to 07:13-07:16 before any job ran; the
    frozen copy was refreshed.
  - **The addendum's first copy** lost one file pattern (a shell substitution); it was restored before any number of
    the new option, and its frozen copy refreshed.
  - **The rule's sample:** the plan named none; the rule was applied to the combined test sample. TTbar alone gives
    the same flags for outer "top or skip".
  - **The "top or skip" option** was added on the physicist's follow-up, by an addendum written before its numbers.
- **Material: none.** No ranker or table was retrained; no test number entered a choice; the options, skip count,
  price and rule are as declared.

### Resources [M]

- 31 guarded `combi.py` jobs on the shared lane (`lane_run.sh` waits for the sweep agent's lock), none killed. Peaks
  below 1.31 GB; 3 threads.
- Internal disk free 22.2-22.6 GB; WDMac free 11 GB at the end (99 % full; the floor is 5 GB). WDMac outputs:
  `eval/cmb_AAAA_OT_BRGBL_*` (20 combination files, tables pickle, checks, Part 1, pairings, report).

### Files

- Plan: `doc-archive/br-gbl/COMBINATORICS_PLAN.md`, with its addendum. Frozen copies:
  `logs/COMBINATORICS_PLAN_as_declared_2026-11-25_0716.md` and `logs/COMBINATORICS_PLAN_with_addendum_2026-11-25_0922.md`.
- Code (`scratch_local/direct_regression_bdt/`): `combi.py` (`diag`, `tables`, `recheck`, `variant`, `cells`,
  `report`), `lane_run.sh`, `run_combi.sh`; `dranker.py` and `combi.py` carry the `partb.SUF` fix.
- WDMac `eval/`:
  - `cmb_AAAA_OT_BRGBL_{val,test}_o<outer>.npz` (outer 00-22, T);
  - `..._tables.pkl`;
  - `..._recheck_{val,test}.json`;
  - `..._diag_{val,test}.json`;
  - `..._cells_{val,test}.json` (with "top or skip"; `_v1` without);
  - `..._secondary_picks.json`;
  - `..._report.md`.
- WDMac `logs/`: `cmb_AAAA_OT_BRGBL_*`.

## Inner top or second with the displaced ranker (2026-11-24, 23:15-23:46 CST)

> **Correction (2026-11-25):** the displaced ranker in this section was trained on, and drew its candidates from, the
> regression-fitted step-1 chain's candidate tables, not the broken-line chain's (a file-selection slip in `dranker.py`).
> On the broken-line chain's candidates the same forests give, for 50 trees × depth 3 with the 20 trees × depth 3 displaced
> ranker (combined test): inner top or second, plus the displaced ranker's top 22.4 / 92.0 (1163) / 557 µm, inner top or second, plus the displaced ranker's top or second 22.4 / 92.1 (1160) / 557, inner top, plus the displaced ranker's top 23.7 / 95.0 (1649) / 537.
> The verdicts stand. See "Outer × inner combinatorics, and what the inner "top, second or skip" option catches".

The physicist's follow-up of 2026-11-24: "Inner 2x2 with displaced top, and inner 2x2 with displaced 2x2 can both be
studied" (this lifts, for this study, the ruling that kept inner top or second out). Two inner options beside the references:
- **Inner top or second, plus the displaced ranker's top (5):** the prompt ranker's best or second on each of the two innermost used inner
  surfaces (4 fits, no empty option), plus the displaced ranker's top choice, which leaves a surface empty below its
  own threshold t_d (5 fits);
- **Inner top or second, plus the displaced ranker's top or second (8):** the inner top or second plus the displaced ranker's best or second on its two
  innermost kept surfaces (8 fits).

The idea came from the previous section's validation-only diagnostic (the inner top or second plus the displaced top at
the picks of inner top, plus the displaced ranker's top). The plan was written before any validation number of these chains (`DISPLACED_2X2_PLAN.md` in this
folder; frozen copy `logs/DISPLACED_2X2_PLAN_as_declared_2026-11-24_2317.md` on WDMac). The test files are the
study's usual ones (TTbar 9, 10 + H→ττ 5); each chain's training and tuning used other files only. Nothing was
retrained: the prompt rankers and the deployed displaced rankers of the previous section (seed 1) are used as they
are. Scenario AAAA, input tracks `_OT`, output tracks `_BRGBL`; outputs `eval/dr22_AAAA_OT_BRGBL_*`, `logs/dr22_AAAA_OT_BRGBL_*` on
WDMac. Code: `dranker.py` (`cand22`, `tune22`, `test22`, `report22`), `run_dr22.sh`. All results [M] unless marked.

### Answer first

- **The pre-declared success criterion (protected columns and a displaced gain against inner top, second or skip) is not met on any of
  the 8 lines.** The tighter validation bound (prompt z0 and b/c-daughter d0 within +0.1 µm of inner top, second or skip, 95 % width
  within 1.05 ×) admitted almost only points at the common price 100 (two points at P_d 50, on the 50 trees × depth 4 side, lost on the declared tie rule), and
  at that price the displaced gain is gone: combined displaced d0 −7 to +24 µm against inner top, second or skip.
- **On the declared second reading, "equivalent at fewer DSPs", inner top or second, plus the displaced ranker's top holds on all 4 lines** (and inner top or second, plus the displaced ranker's top or second on the 2
  lines of the 50 trees × depth 4 prompt side). Recommended prompt side (50 trees × depth 3), 20 trees × depth 3
  displaced ranker, against inner top, second or skip, combined test:
  - prompt z0 −0.1 ± 0.2 µm, 95 % width 0.97 × (TTbar);
  - b/c-daughter d0 +0.5 ± 0.6 µm (TTbar);
  - displaced d0 +5 ± 19 µm;
  - prompt d0 −0.1 µm.
  That is **inner top, second or skip's resolution with 5 fits instead of 9 and about 1,400 instead of 2,220 DSPs per unit**.
- **What inner top or second, plus the displaced ranker's top is:** the inner top or second carries inner top, second or skip's prompt gain (prompt z0 equal, 95 % width 0.94-0.96 ×,
  but displaced d0 +235 to +282 µm); the one displaced candidate at price 100 restores inner top, second or skip's displaced d0 on
  its own. The displaced ranker decides which surface to leave empty, so its single candidate replaces inner top, second or skip's
  five candidates that have an empty surface.
- **Inner top or second, plus the displaced ranker's top or second adds nothing over inner top or second, plus the displaced ranker's top:** the displaced "second" combinations win for 1.4-2.7 % of tracks. On the
  50 trees × depth 3 prompt side the 8-combination option misses the 0.5 µm b/c-daughter bound (+0.55 ± 0.61 and +0.61 ± 0.61 µm, within
  errors).
- **Cost [E]:** inner top or second, plus the displaced ranker's top about 1,400 DSPs per unit (the 8-combination option about 1,390), 3 clocks shorter than inner top, second or skip. It adds the
  displaced forests: 72k LUTs (20 trees × depth 3) or 161k (50 trees × depth 3). **Units per board do not change on
  either device:** the recommended selection is LUT-bound, and inner top or second, plus the displaced ranker's top spends the binding resource (LUTs: VP1802
  48-61 % → 52-65 %) to save the free one (DSPs 47-53 % → 36-42 %). On the VU13P best-resolution unit (50 trees ×
  depth 4 prompt side) the displaced forest pushes the LUTs over the 70 % guide.
- **Recommendation: keep the inner top, second or skip at price 100 in the recommended selection.** Record inner top or second, plus the displaced ranker's top (20 trees ×
  depth 3 displaced ranker, t_d 0.3, the common price 100) as a measured equivalent for a design in which DSPs bind
  and LUTs do not. Inner top or second, plus the displaced ranker's top or second is not worth its top-2 logic.

### What was built

- **Prompt inner top or second:** `fu3.all_options` with options best and second on the two innermost used inner surfaces of the
  top choice (4 combinations, no empty option; where no second exists the "second" combination repeats the best).
- **The displaced ranker's top (in inner top or second, plus the displaced ranker's top):** as in the previous section (best per inner surface if its displaced score ≥ t_d, else empty).
- **The displaced ranker's top or second (in inner top or second, plus the displaced ranker's top or second), the empty rule as declared:** on the two innermost inner surfaces whose displaced best is
  kept, the displaced best or second (the second whatever its score); a surface whose best is below t_d is empty in
  all four. The four share one surface pattern (the hardware reason for the rule). The second is placed on 59-62 % of
  tracks on the innermost varied surface and on 43-47 % on the next (validation, 20 trees × depth 3).
- **Fit counts:** inner top or second, plus the displaced ranker's top = 5 (4 + 1); inner top or second, plus the displaced ranker's top or second = 8 (4 + 4); inner top, second or skip = 9; inner top, second or skip, plus the displaced ranker's top = 10; inner top, plus the displaced ranker's top = 2; inner top = 1.
- **Choice:** lowest χ² + price × (surfaces left empty), surfaces left empty counted against the prompt top choice;
  the prompt combinations at 100, the displaced ones at their own P_d; ties to the earlier candidate.
- **Consistency checks [M]:**
  - the displaced (best, best) combination equals the previous section's displaced top at every t_d (largest
    difference 0.0);
  - the four inner options on the test files equal the previous section's numbers (difference 0.0);
  - alignment by (file, event index, track index) asserted.

### Validation (TTbar 8 + H→ττ 4): the picks [M]

Declared grid t_d ∈ {0.2, 0.3, 0.5} × P_d ∈ {16, 30, 50, 100}, 12 points per chain. Admissible: prompt z0 core and
b/c-daughter d0 core each at most +0.1 µm above inner top, second or skip, prompt z0 95 % width at most 1.05 ×. Pick: the smallest
displaced d0, with every admissible point within 15 µm of it counted as tied and ties going to the larger P_d, then
the larger t_d. Combined validation set, change against inner top, second or skip (prompt z0 / b/c d0 / displaced d0; 95 % width
ratio):

| prompt side | displaced ranker | inner top or second, plus the displaced ranker's top: pick (admissible points) | its change | inner top or second, plus the displaced ranker's top or second: pick (admissible points) | its change |
|---|---|---|---|---|---|
| 50 trees × depth 3 | 20 trees × depth 3 | t_d 0.3, P_d 100 (2) | +0.00 / −0.21 / +4 ± 29; 1.02 × | t_d 0.3, P_d 100 (2) | +0.05 / −0.32 / +3 ± 28; 1.00 × |
| 50 trees × depth 3 | 50 trees × depth 3 | t_d 0.5, P_d 100 (2) | −0.03 / −0.01 / −13 ± 29; 1.04 × | t_d 0.2, P_d 100 (1) | +0.00 / +0.00 / +7 ± 27; 0.96 × |
| 50 trees × depth 4 | 20 trees × depth 3 | t_d 0.3, P_d 100 (1) | −0.23 / +0.09 / −14 ± 25; 1.00 × | t_d 0.3, P_d 100 (1) | −0.11 / −0.25 / −32 ± 26; 1.00 × |
| 50 trees × depth 4 | 50 trees × depth 4 | t_d 0.5, P_d 100 (4) | −0.05 / −0.21 / −58 ± 26; 1.00 × | t_d 0.5, P_d 100 (2) | +0.04 / −0.15 / −62 ± 27; 1.00 × |

- **Every pick is at the common price 100.** The own-price points that buy displaced d0 on validation cost more prompt
  z0 and 95 % width than the tighter bound allows. For example, 50 trees × depth 3 with the 20 trees × depth 3
  displaced ranker, inner top or second, plus the displaced ranker's top:
  - at t_d 0.3 / P_d 50: +0.33 µm prompt z0, 1.12 × width, −30 ± 29 µm displaced d0;
  - at t_d 0.5 / P_d 50: +0.58 µm, 1.24 ×, −41 ± 30 µm.
  The bound did what lesson 8 asked: no pick sits at a validation cost that the test could turn into a failure.
- Full curves: `logs/dr22_AAAA_OT_BRGBL_<ranker>_<size>_tune.log`, `eval/dr22_AAAA_OT_BRGBL_<ranker>_g_<size>_tune.json`.

### Test files, quoted once [M]

Core width ± error (prompt z0: 95 % width in brackets), µm; for H→ττ the first column is prompt d0. Rates as in the
previous section. **Wins:** share of tracks kept on a candidate other than the top choice (prompt / b/c daughters /
displaced, %): "second" = a prompt combination with a second-best cluster and no empty surface; "empty" = an inner top, second or skip
combination with an empty surface; "d-top" = the displaced top; "d-second" = a displaced combination with a second.

**Prompt side 50 trees × depth 3 (the recommended selection).** Picks: 20 trees × depth 3 displaced ranker, both displaced-ranker options at
t_d 0.3, P_d 100; 50 trees × depth 3, the 5-combination option at t_d 0.5 and the 8-combination option at t_d 0.2, both
P_d 100. Inner top, second or skip, plus the displaced ranker's top, and inner top, plus the displaced ranker's top, at the
previous section's picks.

| sample | inner option (outer top) | b/c-daughter d0 (H→ττ: prompt d0) | prompt z0 (95 %) | displaced d0 | prompt d0 | displaced, not b/c, d0 | own IL1 kept | wrong IL1 left out | own IL1 dropped | own IL1 replaced | χ² tail | wins other than the top choice: prompt / b/c / displaced, % |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| TTbar | inner top | 23.9 ± 1.4 | 94.1 ± 1.1 (1667) | 800 ± 72 | 39.0 ± 0.3 | 2029 ± 137 | 0.937 | 0.0 % | 0.0 % | 0.0 % | 21.8 % |  |
| TTbar | inner top, second or skip | 21.9 ± 1.1 | 91.6 ± 1.1 (1217) | 499 ± 54 | 38.1 ± 0.3 | 1490 ± 127 | 0.932 | 36.1 % | 1.0 % | 0.4 % | 17.4 % | second 11.5 / 9.0 / 11.3; empty 3.9 / 6.6 / 17.9 |
| TTbar | inner top or second alone | 22.8 ± 1.2 | 91.6 ± 1.1 (1169) | 780 ± 73 | 38.0 ± 0.3 | 1847 ± 132 | 0.942 | 0.0 % | 0.0 % | 0.5 % | 20.0 % | second 13.0 / 11.1 / 18.5 |
| TTbar | inner top, second or skip, plus the displaced ranker's top (20 trees × depth 3) | 22.0 ± 1.0 | 92.1 ± 1.0 (1269) | 470 ± 49 | 38.1 ± 0.3 | 1374 ± 131 | 0.929 | 48.1 % | 1.4 % | 0.4 % | 16.6 % | second 10.4 / 8.2 / 10.1; empty 1.5 / 3.7 / 4.4; d-top 7.7 / 6.6 / 17.5 |
| TTbar | inner top, plus the displaced ranker's top (20 trees × depth 3) | 23.7 ± 1.4 | 94.1 ± 1.0 (1572) | 494 ± 52 | 39.0 ± 0.3 | 1345 ± 128 | 0.920 | 53.9 % | 2.0 % | 0.0 % | 17.1 % | d-top 12.9 / 12.3 / 25.9 |
| TTbar | **inner top or second, plus the displaced ranker's top (20 trees × depth 3)** | 22.4 ± 1.3 | 91.6 ± 1.0 (1177) | 518 ± 51 | 37.9 ± 0.3 | 1418 ± 128 | 0.934 | 39.0 % | 0.9 % | 0.3 % | 17.5 % | second 10.7 / 8.8 / 11.4; d-top 7.6 / 7.2 / 17.1 |
| TTbar | inner top or second, plus the displaced ranker's top or second (20 trees × depth 3) | 22.5 ± 1.3 | 91.6 ± 1.0 (1160) | 516 ± 51 | 38.0 ± 0.3 | 1417 ± 127 | 0.933 | 39.7 % | 0.9 % | 0.4 % | 17.3 % | second 10.2 / 8.5 / 11.0; d-top 6.8 / 6.5 / 15.5; d-second 1.8 / 1.7 / 2.6 |
| TTbar | inner top, second or skip, plus the displaced ranker's top (50 trees × depth 3) | 22.0 ± 1.1 | 92.0 ± 1.0 (1261) | 465 ± 48 | 38.1 ± 0.3 | 1337 ± 132 | 0.929 | 48.8 % | 1.4 % | 0.3 % | 16.5 % | second 10.4 / 8.1 / 10.0; empty 1.5 / 3.2 / 3.7; d-top 7.2 / 6.7 / 18.2 |
| TTbar | inner top, plus the displaced ranker's top (50 trees × depth 3) | 23.7 ± 1.4 | 94.9 ± 1.1 (1583) | 477 ± 54 | 39.2 ± 0.3 | 1334 ± 129 | 0.917 | 60.1 % | 2.3 % | 0.0 % | 16.5 % | d-top 13.1 / 12.5 / 28.5 |
| TTbar | **inner top or second, plus the displaced ranker's top (50 trees × depth 3)** | 22.0 ± 1.2 | 91.7 ± 1.1 (1209) | 504 ± 51 | 38.0 ± 0.3 | 1446 ± 130 | 0.933 | 42.1 % | 1.1 % | 0.3 % | 17.2 % | second 10.8 / 8.7 / 11.4; d-top 7.1 / 7.6 / 17.8 |
| TTbar | inner top or second, plus the displaced ranker's top or second (50 trees × depth 3) | 22.4 ± 1.3 | 91.3 ± 1.0 (1091) | 527 ± 54 | 37.9 ± 0.3 | 1462 ± 130 | 0.935 | 37.6 % | 0.7 % | 0.4 % | 17.6 % | second 10.3 / 8.6 / 11.3; d-top 6.1 / 5.9 / 14.8; d-second 2.0 / 1.6 / 2.7 |
| H→ττ | inner top | 39.4 ± 0.6 | 97.8 ± 2.7 (1747) | 1291 ± 263 | 39.4 ± 0.6 | 1449 ± 261 | 0.940 | 0.0 % | 0.0 % | 0.0 % | 21.4 % |  |
| H→ττ | inner top, second or skip | 38.6 ± 0.5 | 95.1 ± 2.6 (1243) | 855 ± 225 | 38.6 ± 0.5 | 914 ± 237 | 0.931 | 35.4 % | 1.3 % | 0.6 % | 16.7 % | second 11.4 / 8.0 / 12.2; empty 4.3 / 0.0 / 18.3 |
| H→ττ | inner top or second alone | 38.3 ± 0.6 | 93.9 ± 2.6 (1101) | 1167 ± 252 | 38.3 ± 0.6 | 1218 ± 252 | 0.944 | 0.0 % | 0.0 % | 0.5 % | 19.5 % | second 12.8 / 8.0 / 20.7 |
| H→ττ | inner top, second or skip, plus the displaced ranker's top (20 trees × depth 3) | 38.5 ± 0.6 | 94.8 ± 2.7 (1241) | 802 ± 222 | 38.5 ± 0.6 | 841 ± 237 | 0.930 | 43.5 % | 1.5 % | 0.5 % | 15.8 % | second 10.6 / 4.0 / 10.7; empty 1.8 / 0.0 / 3.1; d-top 7.6 / 8.0 / 18.6 |
| H→ττ | inner top, plus the displaced ranker's top (20 trees × depth 3) | 39.6 ± 0.5 | 99.0 ± 2.7 (1493) | 803 ± 202 | 39.6 ± 0.5 | 846 ± 218 | 0.921 | 49.8 % | 2.1 % | 0.0 % | 16.9 % | d-top 13.0 / 8.0 / 25.7 |
| H→ττ | **inner top or second, plus the displaced ranker's top (20 trees × depth 3)** | 38.4 ± 0.6 | 94.4 ± 2.6 (1101) | 823 ± 235 | 38.4 ± 0.6 | 905 ± 251 | 0.937 | 36.8 % | 0.8 % | 0.4 % | 17.0 % | second 10.8 / 4.0 / 13.1; d-top 7.7 / 8.0 / 16.4 |
| H→ττ | inner top or second, plus the displaced ranker's top or second (20 trees × depth 3) | 38.4 ± 0.6 | 93.9 ± 2.5 (1080) | 866 ± 242 | 38.4 ± 0.6 | 927 ± 255 | 0.936 | 37.3 % | 0.8 % | 0.5 % | 16.9 % | second 10.3 / 4.0 / 12.8; d-top 6.8 / 8.0 / 15.1; d-second 1.9 / 0.0 / 1.9 |
| H→ττ | inner top, second or skip, plus the displaced ranker's top (50 trees × depth 3) | 38.4 ± 0.6 | 94.5 ± 2.7 (1180) | 755 ± 199 | 38.4 ± 0.6 | 819 ± 216 | 0.930 | 42.6 % | 1.4 % | 0.5 % | 15.8 % | second 10.6 / 8.0 / 10.7; empty 1.8 / 0.0 / 3.1; d-top 7.0 / 0.0 / 18.9 |
| H→ττ | inner top, plus the displaced ranker's top (50 trees × depth 3) | 39.7 ± 0.6 | 98.6 ± 2.7 (1428) | 813 ± 199 | 39.7 ± 0.6 | 867 ± 209 | 0.920 | 51.7 % | 2.3 % | 0.0 % | 16.5 % | d-top 13.2 / 4.0 / 28.1 |
| H→ττ | **inner top or second, plus the displaced ranker's top (50 trees × depth 3)** | 38.3 ± 0.6 | 94.0 ± 2.6 (1112) | 834 ± 217 | 38.3 ± 0.6 | 914 ± 239 | 0.935 | 38.8 % | 1.0 % | 0.4 % | 16.7 % | second 10.9 / 8.0 / 12.6; d-top 7.1 / 0.0 / 16.7 |
| H→ττ | inner top or second, plus the displaced ranker's top or second (50 trees × depth 3) | 38.2 ± 0.6 | 93.5 ± 2.6 (1038) | 881 ± 237 | 38.2 ± 0.6 | 967 ± 249 | 0.938 | 34.4 % | 0.6 % | 0.5 % | 17.2 % | second 10.5 / 8.0 / 12.8; d-top 6.2 / 0.0 / 14.3; d-second 1.7 / 0.0 / 2.4 |
| combined | inner top | 23.6 ± 1.3 | 94.7 ± 1.2 (1675) | 866 ± 72 | 39.0 ± 0.3 | 1899 ± 125 | 0.938 | 0.0 % | 0.0 % | 0.0 % | 21.7 % |  |
| combined | inner top, second or skip | 21.9 ± 1.0 | 92.1 ± 1.2 (1194) | 554 ± 54 | 38.2 ± 0.3 | 1372 ± 106 | 0.932 | 35.9 % | 1.1 % | 0.5 % | 17.3 % | second 11.5 / 8.9 / 11.4; empty 3.9 / 6.5 / 17.9 |
| combined | inner top or second alone | 22.6 ± 1.2 | 91.9 ± 1.2 (1153) | 836 ± 68 | 38.1 ± 0.3 | 1701 ± 115 | 0.942 | 0.0 % | 0.0 % | 0.5 % | 19.9 % | second 13.0 / 11.1 / 18.8 |
| combined | inner top, second or skip, plus the displaced ranker's top (20 trees × depth 3) | 22.0 ± 1.0 | 92.5 ± 1.1 (1249) | 517 ± 48 | 38.2 ± 0.3 | 1272 ± 109 | 0.929 | 47.3 % | 1.4 % | 0.4 % | 16.4 % | second 10.4 / 8.1 / 10.2; empty 1.6 / 3.6 / 4.2; d-top 7.6 / 6.7 / 17.7 |
| combined | inner top, plus the displaced ranker's top (20 trees × depth 3) | 23.6 ± 1.2 | 94.9 ± 1.2 (1568) | 543 ± 49 | 39.1 ± 0.3 | 1259 ± 103 | 0.920 | 53.2 % | 2.0 % | 0.0 % | 17.1 % | d-top 12.9 / 12.2 / 25.9 |
| combined | **inner top or second, plus the displaced ranker's top (20 trees × depth 3)** | 22.3 ± 1.2 | 92.0 ± 1.1 (1155) | 560 ± 52 | 38.1 ± 0.3 | 1317 ± 113 | 0.935 | 38.6 % | 0.9 % | 0.3 % | 17.4 % | second 10.8 / 8.7 / 11.7; d-top 7.6 / 7.2 / 17.0 |
| combined | inner top or second, plus the displaced ranker's top or second (20 trees × depth 3) | 22.2 ± 1.2 | 92.1 ± 1.1 (1142) | 558 ± 51 | 38.1 ± 0.3 | 1324 ± 114 | 0.934 | 39.3 % | 0.9 % | 0.4 % | 17.2 % | second 10.2 / 8.5 / 11.3; d-top 6.8 / 6.5 / 15.4; d-second 1.8 / 1.7 / 2.5 |
| combined | inner top, second or skip, plus the displaced ranker's top (50 trees × depth 3) | 21.9 ± 1.1 | 92.4 ± 1.1 (1225) | 514 ± 48 | 38.2 ± 0.3 | 1239 ± 110 | 0.929 | 47.7 % | 1.4 % | 0.4 % | 16.4 % | second 10.5 / 8.1 / 10.1; empty 1.5 / 3.2 / 3.6; d-top 7.1 / 6.6 / 18.3 |
| combined | inner top, plus the displaced ranker's top (50 trees × depth 3) | 23.7 ± 1.2 | 95.5 ± 1.2 (1561) | 529 ± 52 | 39.2 ± 0.3 | 1258 ± 105 | 0.917 | 58.6 % | 2.3 % | 0.0 % | 16.5 % | d-top 13.1 / 12.4 / 28.5 |
| combined | **inner top or second, plus the displaced ranker's top (50 trees × depth 3)** | 21.9 ± 1.1 | 92.1 ± 1.1 (1162) | 552 ± 50 | 38.1 ± 0.3 | 1346 ± 114 | 0.933 | 41.5 % | 1.1 % | 0.3 % | 17.1 % | second 10.8 / 8.7 / 11.6; d-top 7.1 / 7.5 / 17.6 |
| combined | inner top or second, plus the displaced ranker's top or second (50 trees × depth 3) | 22.3 ± 1.2 | 91.7 ± 1.1 (1071) | 579 ± 56 | 38.0 ± 0.3 | 1362 ± 113 | 0.936 | 37.0 % | 0.7 % | 0.4 % | 17.5 % | second 10.3 / 8.6 / 11.5; d-top 6.1 / 5.8 / 14.7; d-second 2.0 / 1.6 / 2.6 |

(seedlessRefit as in the previous sections: TTbar 19.8 / 89.4 (1502) / 365 µm.)

Changes against inner top, second or skip on the same tracks, with the paired error (prompt side 50 trees × depth 3), µm:
b/c-daughter d0 (H→ττ: prompt d0) / prompt z0 / displaced d0 / prompt d0 / displaced not b/c d0; last column the
TTbar prompt z0 95 % width over inner top, second or skip's:

| inner option (outer top) | TTbar | H→ττ | combined | 95 % width ratio |
|---|---|---|---|---|
| inner top | +2.0 ± 0.7 / +2.5 ± 0.5 / +301 ± 39 / +0.9 ± 0.1 / +539 ± 78 | +0.8 ± 0.3 / +2.7 ± 1.0 / +435 ± 138 / +0.8 ± 0.3 / +535 ± 136 | +1.8 ± 0.7 / +2.5 ± 0.4 / +312 ± 39 / +0.8 ± 0.1 / +528 ± 69 | 1.37 |
| inner top or second alone | +0.9 ± 0.5 / −0.0 ± 0.3 / +282 ± 39 / −0.1 ± 0.1 / +357 ± 72 | −0.3 ± 0.2 / −1.1 ± 0.6 / +312 ± 114 / −0.3 ± 0.2 / +304 ± 111 | +0.8 ± 0.5 / −0.2 ± 0.2 / +281 ± 33 / −0.1 ± 0.1 / +329 ± 55 | 0.96 |
| inner top, second or skip, plus the displaced ranker's top (20 trees × depth 3) | +0.1 ± 0.2 / +0.5 ± 0.2 / −29 ± 19 / +0.1 ± 0.0 / −116 ± 43 | −0.1 ± 0.1 / −0.3 ± 0.5 / −53 ± 50 / −0.1 ± 0.1 / −74 ± 59 | +0.1 ± 0.2 / +0.3 ± 0.2 / −37 ± 17 / +0.0 ± 0.0 / −99 ± 35 | 1.04 |
| inner top, plus the displaced ranker's top (20 trees × depth 3) | +1.8 ± 0.7 / +2.5 ± 0.4 / −5 ± 24 / +0.9 ± 0.1 / −145 ± 56 | +1.0 ± 0.2 / +4.0 ± 1.2 / −52 ± 95 / +1.0 ± 0.2 / −68 ± 106 | +1.8 ± 0.7 / +2.7 ± 0.4 / −12 ± 23 / +0.9 ± 0.1 / −113 ± 45 | 1.29 |
| **inner top or second, plus the displaced ranker's top (20 trees × depth 3)** | +0.5 ± 0.6 / −0.0 ± 0.2 / +20 ± 16 / −0.1 ± 0.1 / −73 ± 41 | −0.2 ± 0.2 / −0.7 ± 0.5 / −32 ± 69 / −0.2 ± 0.2 / −9 ± 84 | +0.5 ± 0.5 / −0.1 ± 0.2 / +5 ± 19 / −0.1 ± 0.1 / −55 ± 37 | 0.97 |
| inner top or second, plus the displaced ranker's top or second (20 trees × depth 3) | +0.6 ± 0.6 / +0.0 ± 0.3 / +17 ± 16 / −0.1 ± 0.1 / −73 ± 42 | −0.2 ± 0.2 / −1.1 ± 0.5 / +11 ± 81 / −0.2 ± 0.2 / +13 ± 93 | +0.4 ± 0.5 / −0.1 ± 0.2 / +4 ± 19 / −0.1 ± 0.1 / −48 ± 39 | 0.95 |
| inner top, second or skip, plus the displaced ranker's top (50 trees × depth 3) | +0.1 ± 0.2 / +0.4 ± 0.2 / −34 ± 20 / +0.1 ± 0.1 / −153 ± 40 | −0.2 ± 0.1 / −0.5 ± 0.5 / −100 ± 74 / −0.2 ± 0.1 / −95 ± 81 | +0.1 ± 0.2 / +0.3 ± 0.2 / −40 ± 19 / +0.0 ± 0.0 / −133 ± 36 | 1.04 |
| inner top, plus the displaced ranker's top (50 trees × depth 3) | +1.9 ± 0.7 / +3.3 ± 0.4 / −22 ± 26 / +1.1 ± 0.1 / −156 ± 56 | +1.1 ± 0.3 / +3.6 ± 1.1 / −43 ± 94 / +1.1 ± 0.3 / −47 ± 106 | +1.8 ± 0.7 / +3.4 ± 0.4 / −26 ± 25 / +1.0 ± 0.1 / −113 ± 44 | 1.30 |
| **inner top or second, plus the displaced ranker's top (50 trees × depth 3)** | +0.2 ± 0.6 / +0.1 ± 0.2 / +5 ± 16 / −0.1 ± 0.1 / −44 ± 42 | −0.3 ± 0.2 / −1.0 ± 0.5 / −21 ± 77 / −0.3 ± 0.2 / −1 ± 85 | +0.0 ± 0.5 / −0.1 ± 0.2 / −3 ± 17 / −0.1 ± 0.1 / −25 ± 38 | 0.99 |
| inner top or second, plus the displaced ranker's top or second (50 trees × depth 3) | +0.5 ± 0.6 / −0.3 ± 0.2 / +28 ± 16 / −0.2 ± 0.1 / −29 ± 41 | −0.4 ± 0.2 / −1.6 ± 0.6 / +26 ± 80 / −0.4 ± 0.2 / +53 ± 84 | +0.4 ± 0.5 / −0.5 ± 0.2 / +24 ± 19 / −0.2 ± 0.1 / −10 ± 38 | 0.90 |

**Prompt side 50 trees × depth 4 (best resolution).** Picks: 20 trees × depth 3 displaced ranker, both displaced-ranker options at t_d 0.3;
50 trees × depth 4, both displaced-ranker options at t_d 0.5; all P_d 100.

| sample | inner option (outer top) | b/c-daughter d0 (H→ττ: prompt d0) | prompt z0 (95 %) | displaced d0 | prompt d0 | displaced, not b/c, d0 | own IL1 kept | wrong IL1 left out | own IL1 dropped | own IL1 replaced | χ² tail | wins other than the top choice: prompt / b/c / displaced, % |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| TTbar | inner top | 22.8 ± 1.3 | 92.8 ± 1.1 (1335) | 756 ± 77 | 38.5 ± 0.3 | 1874 ± 136 | 0.941 | 0.0 % | 0.0 % | 0.0 % | 21.0 % |  |
| TTbar | inner top, second or skip | 21.5 ± 1.0 | 91.0 ± 1.0 (1041) | 468 ± 49 | 37.8 ± 0.3 | 1367 ± 120 | 0.935 | 34.3 % | 1.0 % | 0.4 % | 17.3 % | second 11.1 / 8.7 / 10.5; empty 3.3 / 5.9 / 14.8 |
| TTbar | inner top or second alone | 22.1 ± 1.2 | 90.8 ± 1.0 (982) | 708 ± 75 | 37.7 ± 0.3 | 1734 ± 126 | 0.944 | 0.0 % | 0.0 % | 0.5 % | 19.4 % | second 12.4 / 10.4 / 16.3 |
| TTbar | inner top, second or skip, plus the displaced ranker's top (20 trees × depth 3) | 21.4 ± 1.0 | 91.5 ± 1.0 (1127) | 472 ± 50 | 37.9 ± 0.3 | 1319 ± 122 | 0.931 | 45.5 % | 1.5 % | 0.3 % | 16.2 % | second 10.0 / 7.7 / 9.0; empty 1.1 / 3.1 / 3.1; d-top 7.4 / 7.0 / 16.1 |
| TTbar | inner top, plus the displaced ranker's top (20 trees × depth 3) | 22.8 ± 1.3 | 93.8 ± 1.2 (1368) | 477 ± 56 | 38.5 ± 0.3 | 1395 ± 130 | 0.925 | 47.9 % | 1.8 % | 0.0 % | 16.9 % | d-top 11.4 / 11.0 / 21.0 |
| TTbar | **inner top or second, plus the displaced ranker's top (20 trees × depth 3)** | 21.7 ± 1.1 | 91.1 ± 1.0 (1001) | 484 ± 51 | 37.7 ± 0.3 | 1378 ± 119 | 0.937 | 34.6 % | 0.8 % | 0.3 % | 17.2 % | second 10.3 / 8.0 / 10.3; d-top 7.2 / 7.0 / 14.1 |
| TTbar | inner top or second, plus the displaced ranker's top or second (20 trees × depth 3) | 21.9 ± 1.2 | 91.1 ± 1.0 (990) | 481 ± 52 | 37.8 ± 0.3 | 1378 ± 119 | 0.936 | 35.1 % | 0.8 % | 0.4 % | 17.1 % | second 9.7 / 7.8 / 10.0; d-top 6.3 / 5.9 / 12.6; d-second 1.9 / 2.0 / 2.5 |
| TTbar | inner top, second or skip, plus the displaced ranker's top (50 trees × depth 4) | 21.5 ± 1.0 | 91.5 ± 1.0 (1109) | 451 ± 47 | 37.9 ± 0.3 | 1306 ± 125 | 0.931 | 46.4 % | 1.4 % | 0.3 % | 16.2 % | second 10.1 / 7.7 / 9.3; empty 1.1 / 2.8 / 2.7; d-top 7.2 / 7.3 / 16.1 |
| TTbar | inner top, plus the displaced ranker's top (50 trees × depth 4) | 22.7 ± 1.3 | 93.4 ± 1.1 (1261) | 475 ± 50 | 38.4 ± 0.3 | 1356 ± 132 | 0.926 | 50.9 % | 1.7 % | 0.0 % | 17.1 % | d-top 12.2 / 11.8 / 21.8 |
| TTbar | **inner top or second, plus the displaced ranker's top (50 trees × depth 4)** | 21.6 ± 1.1 | 91.2 ± 1.0 (1028) | 477 ± 49 | 37.7 ± 0.3 | 1360 ± 119 | 0.936 | 37.1 % | 1.0 % | 0.3 % | 17.0 % | second 10.5 / 8.3 / 10.6; d-top 6.9 / 7.6 / 14.4 |
| TTbar | inner top or second, plus the displaced ranker's top or second (50 trees × depth 4) | 21.7 ± 1.1 | 91.1 ± 1.0 (1031) | 473 ± 49 | 37.7 ± 0.3 | 1360 ± 120 | 0.935 | 37.3 % | 1.0 % | 0.4 % | 16.8 % | second 9.9 / 7.8 / 10.1; d-top 6.1 / 7.0 / 13.0; d-second 1.8 / 1.4 / 2.3 |
| H→ττ | inner top | 38.6 ± 0.6 | 94.8 ± 2.5 (1126) | 1151 ± 234 | 38.6 ± 0.6 | 1226 ± 237 | 0.945 | 0.0 % | 0.0 % | 0.0 % | 20.2 % |  |
| H→ττ | inner top, second or skip | 38.3 ± 0.6 | 93.7 ± 2.5 (1019) | 800 ± 236 | 38.3 ± 0.6 | 865 ± 250 | 0.935 | 33.5 % | 1.2 % | 0.4 % | 16.4 % | second 10.8 / 8.0 / 10.3; empty 3.6 / 0.0 / 17.6 |
| H→ττ | inner top or second alone | 38.1 ± 0.6 | 93.2 ± 2.5 (875) | 1149 ± 238 | 38.1 ± 0.6 | 1198 ± 238 | 0.946 | 0.0 % | 0.0 % | 0.4 % | 18.8 % | second 12.2 / 8.0 / 17.1 |
| H→ττ | inner top, second or skip, plus the displaced ranker's top (20 trees × depth 3) | 38.4 ± 0.6 | 94.7 ± 2.5 (1026) | 748 ± 234 | 38.4 ± 0.6 | 768 ± 252 | 0.932 | 44.5 % | 1.6 % | 0.3 % | 15.5 % | second 9.8 / 8.0 / 9.6; empty 1.3 / 0.0 / 1.7; d-top 7.6 / 8.0 / 18.8 |
| H→ττ | inner top, plus the displaced ranker's top (20 trees × depth 3) | 39.0 ± 0.6 | 96.3 ± 2.7 (1282) | 755 ± 236 | 39.0 ± 0.6 | 800 ± 255 | 0.926 | 46.7 % | 2.0 % | 0.0 % | 16.2 % | d-top 11.6 / 16.0 / 23.1 |
| H→ττ | **inner top or second, plus the displaced ranker's top (20 trees × depth 3)** | 38.1 ± 0.6 | 94.2 ± 2.6 (976) | 792 ± 236 | 38.1 ± 0.6 | 825 ± 256 | 0.940 | 37.4 % | 0.8 % | 0.3 % | 16.5 % | second 10.1 / 8.0 / 10.6; d-top 7.4 / 8.0 / 16.9 |
| H→ττ | inner top or second, plus the displaced ranker's top or second (20 trees × depth 3) | 38.1 ± 0.6 | 94.0 ± 2.6 (965) | 792 ± 224 | 38.1 ± 0.6 | 825 ± 242 | 0.939 | 37.4 % | 0.8 % | 0.4 % | 16.5 % | second 9.5 / 8.0 / 10.3; d-top 6.5 / 8.0 / 14.9; d-second 2.0 / 0.0 / 2.6 |
| H→ττ | inner top, second or skip, plus the displaced ranker's top (50 trees × depth 4) | 38.4 ± 0.6 | 94.3 ± 2.7 (1053) | 755 ± 226 | 38.4 ± 0.6 | 778 ± 241 | 0.932 | 45.1 % | 1.7 % | 0.3 % | 15.4 % | second 9.8 / 8.0 / 9.3; empty 1.3 / 0.0 / 1.8; d-top 7.6 / 4.0 / 18.9 |
| H→ττ | inner top, plus the displaced ranker's top (50 trees × depth 4) | 39.0 ± 0.6 | 96.4 ± 2.6 (1202) | 763 ± 236 | 39.0 ± 0.6 | 817 ± 243 | 0.928 | 49.5 % | 1.8 % | 0.0 % | 16.4 % | d-top 12.2 / 8.0 / 24.4 |
| H→ττ | **inner top or second, plus the displaced ranker's top (50 trees × depth 4)** | 38.1 ± 0.6 | 93.7 ± 2.6 (991) | 776 ± 227 | 38.1 ± 0.6 | 815 ± 244 | 0.937 | 39.6 % | 1.1 % | 0.3 % | 16.1 % | second 10.2 / 8.0 / 10.3; d-top 7.5 / 8.0 / 17.5 |
| H→ττ | inner top or second, plus the displaced ranker's top or second (50 trees × depth 4) | 38.0 ± 0.6 | 93.9 ± 2.6 (999) | 798 ± 231 | 38.0 ± 0.6 | 843 ± 250 | 0.936 | 39.6 % | 1.1 % | 0.4 % | 16.0 % | second 9.7 / 8.0 / 10.0; d-top 6.6 / 8.0 / 16.2; d-second 1.9 / 0.0 / 1.9 |
| combined | inner top | 22.7 ± 1.2 | 93.2 ± 1.2 (1310) | 803 ± 72 | 38.5 ± 0.3 | 1733 ± 129 | 0.942 | 0.0 % | 0.0 % | 0.0 % | 20.8 % |  |
| combined | inner top, second or skip | 21.4 ± 1.0 | 91.3 ± 1.2 (1037) | 523 ± 51 | 37.8 ± 0.3 | 1265 ± 100 | 0.935 | 34.1 % | 1.0 % | 0.4 % | 17.1 % | second 11.0 / 8.7 / 10.4; empty 3.4 / 5.8 / 15.2 |
| combined | inner top or second alone | 22.0 ± 1.1 | 91.3 ± 1.2 (969) | 758 ± 70 | 37.7 ± 0.3 | 1599 ± 113 | 0.944 | 0.0 % | 0.0 % | 0.5 % | 19.3 % | second 12.4 / 10.4 / 16.4 |
| combined | inner top, second or skip, plus the displaced ranker's top (20 trees × depth 3) | 21.3 ± 1.0 | 92.2 ± 1.1 (1110) | 511 ± 48 | 38.0 ± 0.3 | 1218 ± 101 | 0.931 | 45.4 % | 1.5 % | 0.3 % | 16.1 % | second 10.0 / 7.7 / 9.1; empty 1.1 / 3.0 / 2.9; d-top 7.5 / 7.0 / 16.5 |
| combined | inner top, plus the displaced ranker's top (20 trees × depth 3) | 22.7 ± 1.2 | 94.2 ± 1.2 (1340) | 519 ± 53 | 38.6 ± 0.3 | 1295 ± 108 | 0.925 | 47.7 % | 1.8 % | 0.0 % | 16.8 % | d-top 11.4 / 11.1 / 21.3 |
| combined | **inner top or second, plus the displaced ranker's top (20 trees × depth 3)** | 21.7 ± 1.1 | 91.6 ± 1.1 (996) | 534 ± 52 | 37.8 ± 0.3 | 1269 ± 100 | 0.938 | 35.1 % | 0.8 % | 0.3 % | 17.1 % | second 10.3 / 8.0 / 10.4; d-top 7.2 / 7.0 / 14.6 |
| combined | inner top or second, plus the displaced ranker's top or second (20 trees × depth 3) | 21.8 ± 1.1 | 91.6 ± 1.1 (990) | 529 ± 52 | 37.8 ± 0.3 | 1269 ± 100 | 0.937 | 35.5 % | 0.8 % | 0.4 % | 17.0 % | second 9.7 / 7.8 / 10.0; d-top 6.4 / 5.9 / 12.9; d-second 1.9 / 1.9 / 2.5 |
| combined | inner top, second or skip, plus the displaced ranker's top (50 trees × depth 4) | 21.4 ± 1.0 | 91.9 ± 1.1 (1097) | 495 ± 47 | 37.9 ± 0.3 | 1208 ± 102 | 0.931 | 46.1 % | 1.5 % | 0.3 % | 16.1 % | second 10.1 / 7.7 / 9.3; empty 1.1 / 2.8 / 2.6; d-top 7.3 / 7.3 / 16.5 |
| combined | inner top, plus the displaced ranker's top (50 trees × depth 4) | 22.6 ± 1.2 | 93.9 ± 1.2 (1256) | 515 ± 50 | 38.5 ± 0.3 | 1275 ± 107 | 0.927 | 50.7 % | 1.7 % | 0.0 % | 17.0 % | d-top 12.2 / 11.8 / 22.2 |
| combined | **inner top or second, plus the displaced ranker's top (50 trees × depth 4)** | 21.5 ± 1.0 | 91.7 ± 1.1 (1010) | 517 ± 48 | 37.8 ± 0.3 | 1255 ± 101 | 0.936 | 37.5 % | 1.0 % | 0.3 % | 16.8 % | second 10.4 / 8.3 / 10.5; d-top 7.0 / 7.6 / 14.9 |
| combined | inner top or second, plus the displaced ranker's top or second (50 trees × depth 4) | 21.6 ± 1.0 | 91.6 ± 1.1 (1016) | 516 ± 50 | 37.7 ± 0.3 | 1266 ± 103 | 0.935 | 37.7 % | 1.0 % | 0.4 % | 16.7 % | second 9.8 / 7.8 / 10.1; d-top 6.2 / 7.0 / 13.5; d-second 1.8 / 1.4 / 2.2 |

Changes against inner top, second or skip (prompt side 50 trees × depth 4), the same columns:

| inner option (outer top) | TTbar | H→ττ | combined | 95 % width ratio |
|---|---|---|---|---|
| inner top | +1.3 ± 0.7 / +1.8 ± 0.4 / +288 ± 43 / +0.7 ± 0.1 / +507 ± 77 | +0.3 ± 0.3 / +1.1 ± 1.1 / +350 ± 126 / +0.3 ± 0.3 / +362 ± 122 | +1.3 ± 0.7 / +1.8 ± 0.4 / +280 ± 41 / +0.6 ± 0.1 / +468 ± 71 | 1.28 |
| inner top or second alone | +0.7 ± 0.6 / −0.1 ± 0.3 / +240 ± 43 / −0.1 ± 0.1 / +367 ± 65 | −0.3 ± 0.2 / −0.5 ± 0.5 / +349 ± 130 / −0.3 ± 0.2 / +334 ± 128 | +0.6 ± 0.5 / −0.0 ± 0.2 / +235 ± 39 / −0.1 ± 0.1 / +333 ± 58 | 0.94 |
| inner top, second or skip, plus the displaced ranker's top (20 trees × depth 3) | −0.0 ± 0.3 / +0.5 ± 0.2 / +4 ± 16 / +0.1 ± 0.1 / −47 ± 35 | +0.1 ± 0.1 / +1.0 ± 0.6 / −52 ± 73 / +0.1 ± 0.1 / −96 ± 78 | −0.0 ± 0.3 / +0.8 ± 0.2 / −12 ± 16 / +0.1 ± 0.1 / −48 ± 32 | 1.08 |
| inner top, plus the displaced ranker's top (20 trees × depth 3) | +1.4 ± 0.7 / +2.8 ± 0.4 / +8 ± 22 / +0.8 ± 0.1 / +29 ± 48 | +0.7 ± 0.3 / +2.6 ± 1.1 / −45 ± 78 / +0.7 ± 0.3 / −65 ± 78 | +1.3 ± 0.6 / +2.8 ± 0.4 / −3 ± 22 / +0.8 ± 0.1 / +29 ± 41 | 1.31 |
| **inner top or second, plus the displaced ranker's top (20 trees × depth 3)** | +0.3 ± 0.5 / +0.1 ± 0.2 / +16 ± 16 / −0.1 ± 0.1 / +11 ± 39 | −0.2 ± 0.2 / +0.5 ± 0.5 / −9 ± 70 / −0.2 ± 0.2 / −39 ± 68 | +0.3 ± 0.4 / +0.3 ± 0.2 / +11 ± 17 / −0.1 ± 0.1 / +3 ± 32 | 0.96 |
| inner top or second, plus the displaced ranker's top or second (20 trees × depth 3) | +0.4 ± 0.6 / +0.1 ± 0.2 / +12 ± 17 / −0.0 ± 0.1 / +11 ± 39 | −0.2 ± 0.2 / +0.3 ± 0.6 / −9 ± 70 / −0.2 ± 0.2 / −39 ± 66 | +0.5 ± 0.5 / +0.2 ± 0.2 / +6 ± 16 / −0.1 ± 0.1 / +3 ± 33 | 0.95 |
| inner top, second or skip, plus the displaced ranker's top (50 trees × depth 4) | +0.1 ± 0.2 / +0.5 ± 0.2 / −17 ± 16 / +0.1 ± 0.1 / −61 ± 35 | +0.0 ± 0.1 / +0.6 ± 0.5 / −45 ± 63 / +0.0 ± 0.1 / −86 ± 66 | +0.0 ± 0.2 / +0.6 ± 0.2 / −28 ± 16 / +0.1 ± 0.1 / −58 ± 31 | 1.07 |
| inner top, plus the displaced ranker's top (50 trees × depth 4) | +1.2 ± 0.7 / +2.4 ± 0.4 / +6 ± 20 / +0.6 ± 0.1 / −10 ± 51 | +0.7 ± 0.2 / +2.7 ± 1.1 / −37 ± 75 / +0.7 ± 0.2 / −47 ± 84 | +1.2 ± 0.6 / +2.5 ± 0.4 / −8 ± 19 / +0.6 ± 0.1 / +10 ± 40 | 1.21 |
| **inner top or second, plus the displaced ranker's top (50 trees × depth 4)** | +0.1 ± 0.5 / +0.2 ± 0.2 / +9 ± 15 / −0.1 ± 0.1 / −6 ± 35 | −0.2 ± 0.2 / −0.0 ± 0.5 / −24 ± 68 / −0.2 ± 0.2 / −49 ± 61 | +0.2 ± 0.4 / +0.4 ± 0.2 / −6 ± 16 / −0.1 ± 0.1 / −11 ± 32 | 0.99 |
| inner top or second, plus the displaced ranker's top or second (50 trees × depth 4) | +0.3 ± 0.5 / +0.2 ± 0.2 / +4 ± 15 / −0.1 ± 0.1 / −6 ± 35 | −0.3 ± 0.2 / +0.2 ± 0.6 / −3 ± 77 / −0.3 ± 0.2 / −21 ± 74 | +0.2 ± 0.4 / +0.2 ± 0.2 / −7 ± 16 / −0.1 ± 0.1 / +1 ± 32 | 0.99 |

Full tables and verdicts: `logs/dr22_AAAA_OT_BRGBL_<ranker>_<size>_test.log`, `..._report.log`;
`eval/dr22_AAAA_OT_BRGBL_<ranker>_g_<size>_{test,verdict}.json`.

### Verdicts against the pre-declared criterion

Criterion against inner top, second or skip:
1. TTbar b/c-daughter d0 at most +2 paired errors and +0.5 µm above it;
2. TTbar prompt z0 the same;
3. H→ττ prompt z0 at most +2 paired errors;
4. TTbar prompt z0 95 % width at most 1.10 ×;
5. combined displaced d0 better by more than 2 paired errors.
Second reading (declared): 1-4, and the combined displaced d0 not worse by more than 2 paired errors.

| prompt side | displaced ranker | inner option (outer top) | protected columns (TTbar b/c d0 / TTbar prompt z0 / H→ττ prompt z0 / 95 % width) | displaced d0 (combined) | **criterion** | second reading |
|---|---|---|---|---|---|---|
| 50 trees × depth 3 | 20 trees × depth 3 | inner top or second, plus the displaced ranker's top | hold: +0.48 ± 0.60 / −0.04 ± 0.24 / −0.68 ± 0.52 / 0.97 × | +5 ± 19 | **not met** (no gain) | **equivalent** |
| 50 trees × depth 3 | 20 trees × depth 3 | inner top or second, plus the displaced ranker's top or second | b/c +0.61 ± 0.61 over 0.5 µm; prompt z0 +0.04 ± 0.26; H→ττ −1.15 ± 0.50; 0.95 × | +4 ± 19 | not met | not equivalent (b/c point bound) |
| 50 trees × depth 3 | 50 trees × depth 3 | inner top or second, plus the displaced ranker's top | hold: +0.16 ± 0.55 / +0.12 ± 0.22 / −1.05 ± 0.49 / 0.99 × | −3 ± 17 | **not met** (no gain) | **equivalent** |
| 50 trees × depth 3 | 50 trees × depth 3 | inner top or second, plus the displaced ranker's top or second | b/c +0.55 ± 0.61 over 0.5 µm; prompt z0 −0.31 ± 0.25; H→ττ −1.61 ± 0.57; 0.90 × | +24 ± 19 | not met | not equivalent (b/c point bound) |
| 50 trees × depth 4 | 20 trees × depth 3 | inner top or second, plus the displaced ranker's top | hold: +0.26 ± 0.55 / +0.14 ± 0.24 / +0.48 ± 0.52 / 0.96 × | +11 ± 17 | not met | equivalent |
| 50 trees × depth 4 | 20 trees × depth 3 | inner top or second, plus the displaced ranker's top or second | hold: +0.40 ± 0.58 / +0.11 ± 0.24 / +0.29 ± 0.58 / 0.95 × | +6 ± 16 | not met | equivalent |
| 50 trees × depth 4 | 50 trees × depth 4 | inner top or second, plus the displaced ranker's top | hold: +0.15 ± 0.52 / +0.25 ± 0.21 / −0.05 ± 0.54 / 0.99 × | −6 ± 16 | not met | equivalent |
| 50 trees × depth 4 | 50 trees × depth 4 | inner top or second, plus the displaced ranker's top or second | hold: +0.26 ± 0.52 / +0.18 ± 0.21 / +0.22 ± 0.56 / 0.99 × | −7 ± 16 | not met | equivalent |

**Overall, as declared: the success criterion is not met on any line** (the displaced gain is missing everywhere).
On the second reading, inner top or second, plus the displaced ranker's top is equivalent to inner top, second or skip on all 4 lines and inner top or second, plus the displaced ranker's top or second on the 2 lines of the 50 trees ×
depth 4 prompt side; B's two misses are point values over the 0.5 µm b/c bound with ±0.6 µm errors.

### Cost per unit (2 pipelines) [E]

Basis as declared: at the largest pattern (k = 8, n_o = 12 outer coordinates), a fit with its own pattern 10 k and its χ²
n² + n (352 per pipeline together); an inner top or second sharing one pattern 10 (k + 2) + n_o² + 5 n_o + 44 = 348 per pipeline (the
final tables' 696 per unit); 12 LUTs per trained split node; one coefficient read with fit and χ² coefficients = 108
UltraRAM per pair of pipelines; 360 MHz clocks = 240 MHz counts × 1.5.

| inner option (outer top) | fits | DSPs per unit (fits + χ²) | against inner top, second or skip | displaced-forest LUTs | other LUTs (fit, choice, displaced top-1 / top-2) | coefficient UltraRAM | final fit and choice, clocks at 360 MHz |
|---|---|---|---|---|---|---|---|
| inner top | 1 | 160 | −2,060 | — | 5k | 40 | 15-18 |
| inner top, second or skip | 9 | 2,220 | — | — | 10k | 110 (as carried) | 33-41 |
| inner top or second alone | 4 | 696 | −1,524 | — | 8k | 110 (as carried) | 30-38 |
| inner top, second or skip, plus the displaced ranker's top | 10 | 2,924 | +704 | 72k / 161k / 255k | about 12k + 4-6k | about 218 | 33-41 |
| inner top, plus the displaced ranker's top | 2 | 1,408 | −812 | the same | about 8k + 4-6k | about 216 | 27-33 |
| **inner top or second, plus the displaced ranker's top** | **5** | **1,400** (2 × (348 + 352)) | **−820** | the same | about 10k + 4-6k | about 216 | **30-38** (argmin over 5: 3 levels) |
| inner top or second, plus the displaced ranker's top or second | 8 | 1,392 (2 × (348 + 348)) | −828 | the same | about 12k + 6-8k (top-2 per surface) | about 216 | 30-38 (argmin over 8: 3 levels) |

The displaced-forest LUTs are 72k for 20 trees × depth 3, 161k for 50 trees × depth 3 and 255k for 50 trees × depth 4
(node counts of the deployed forests). Ranking round 2 is unchanged in every pairing (20-23 clocks beside 50 trees ×
depth 3, 21-24 beside 50 trees × depth 4).

- **Fit count is not the DSP count.** The χ² of each separate surface pattern dominates. B's 8 fits cost what A's 5 do,
  because the displaced ranker's top or second shares one pattern by the declared empty rule (four separate patterns would be
  4 × 352 = 1,408 per pipeline: about 3,510 per unit). Inner top, second or skip's 9 fits span four patterns.
- **Units per board** [E, against the final tables; "binds" = the first resource over its limit: LUTs at 70 %, the rest
  at 100 %]:

  | device, selection | inner top, second or skip today: LUTs / DSPs | inner top or second, plus the displaced ranker's top with 20 trees × depth 3 | inner top or second, plus the displaced ranker's top with the size-matched displaced forest | units per board |
  |---|---|---|---|---|
  | VP1802, recommended (3 units on 4 pipelines) | 48-61 % / 47-53 % | 52-65 % / 36-42 % | 50 trees × depth 3: 58-71 % / 36-42 % | 3, unchanged (with 50 trees × depth 3 the upper estimate touches the 70 % guide) |
  | VU13P, recommended (1 unit) | 43-51 % / 32-34 % | 47-55 % / 25-27 % | 52-60 % / 25-27 % | 1, unchanged |
  | VP1802, best resolution (2 units on 3 pipelines) | 51-59 % / 60-71 % | 54-62 % / 51-62 % | 50 trees × depth 4: 62-70 % / 51-62 % | 2, unchanged; 3 units would still need 73-86 % of the LUTs |
  | VU13P, best resolution (1 unit) | 63-71 % / 46-52 % | 67-75 % / 39-45 % | 50 trees × depth 4: 78-86 % / 39-45 % | 1, but **over the 70 % LUT guide** at the upper (20 trees × depth 3) or every (50 trees × depth 4) estimate |

  The swap spends LUTs, the resource that binds, to save DSPs, which do not. It would pay only in a design where DSPs
  bind (for example a larger network on DSPs).
- **UltraRAM:** two coefficient reads with χ² coefficients (prompt pattern, displaced pattern), about 216; inner top, second or skip's
  carried 110 may be low (previous section). UltraRAM never binds.
- **Latency:** The two displaced-ranker options are 3 clocks (8 ns) shorter than inner top, second or skip; the displaced forests run beside the prompt ones.

### Recommendation

**Keep the inner top, second or skip at price 100 in the recommended selection.** Inner top or second, plus the displaced ranker's top (inner top or second + the displaced top choice at
the common price 100) is inner top, second or skip's equal within errors on every column at 5 fits and about 820 fewer DSPs per unit.
But it costs 72k LUTs, and LUTs, not DSPs, decide the units per board on both devices. Record it as the measured
alternative for a DSP-bound design; prefer the 20 trees × depth 3 displaced ranker (the larger one buys nothing
measurable here). Inner top or second, plus the displaced ranker's top or second is not worth its extra logic.

### Choices for the physicist (each with the alternative)

1. **Inner top, second or skip (9), or inner top or second, plus the displaced ranker's top (5).** The resolution is the same within errors. Inner top or second, plus the displaced ranker's top saves 820 DSPs, 4 fits and 3 clocks and
   costs 72k LUTs plus a second set of 24 forests to train and maintain. Choose inner top or second, plus the displaced ranker's top only if DSPs become the binding
   resource.
2. **The validation bound decided the price.** The bound declared from lesson 8 (+0.1 µm, 1.05 ×) admitted only the
   common price 100, so inner top or second, plus the displaced ranker's top gives no displaced gain. A looser bound (+0.5 µm, as in the earlier studies) would pick
   an own price of 30-50 and buy, on validation, about −30 to −65 µm of displaced d0 for +0.3 to +1.0 µm of prompt z0
   and a 12-36 % wider 95 % width (50 trees × depth 3 prompt side, 20 trees × depth 3 displaced ranker). The previous section's inner top, second or skip, plus the displaced ranker's top test numbers suggest that trade then fails the 2-error
   prompt bound on test.
3. **The empty rule of inner top or second, plus the displaced ranker's top or second** (per surface, by the displaced best) keeps one pattern and the DSPs at about 1,390. An
   empty option per displaced combination (a displaced inner top, second or skip) would cost about 9 more fits and four more patterns
   (about +1,500 DSPs). Not tried; B's displaced "second" already wins for only 2 % of tracks.
4. **The inner top or second alone** (4 fits, 696 DSPs, no displaced ranker) equals inner top, second or skip in prompt z0 with a narrower
   95 % width (0.94-0.96 ×). It loses 235-282 µm of displaced d0 and is 0.6-0.9 µm worse in TTbar b/c-daughter d0. The
   displaced top choice is what restores the displaced d0.
5. **Which displaced ranker:** 20 trees × depth 3 (72k LUTs) and the size-matched one (161k / 255k) are equal within
   errors in inner top or second, plus the displaced ranker's top on both prompt sides.

### Deviations from the plan

- **Minor, documented:**
  - The plan header first gave its time span as 23:15-23:25; it was corrected to 23:15-23:17 before any job ran, and the
    frozen copy was refreshed (identical otherwise).
  - The shared guard lock (another agent's sweep holds it between short jobs) refused 21 starts; the runner was
    stopped while idle and restarted with a wait-for-free-lock loop; finished steps were skipped.
  - My restart's process match also ended my own log-watching processes; no job or other agent's process was
    affected.
- **Material: none.** No test file entered a choice; no ranker was retrained; the candidates, empty rule, grid, bound,
  pick rule and criterion are as declared; the reference chains reproduce the earlier numbers exactly.

### Resources [M]

- 20 guarded `dranker.py` jobs (8 candidate builds, 4 tunings, 4 tests, 4 reports) and one table job, none killed;
  21 starts refused by the shared lock before the runner's wait was fixed. Peaks: candidate builds 0.97-1.26 GB (72-97 s), tuning 0.61-0.64 GB (12 s), test 0.61-0.74 GB (7 s).
  3 threads.
- Internal disk free 23.4 GB throughout. New WDMac outputs: `eval/dr22_AAAA_OT_BRGBL_*` (8 candidate files, 4 tune,
  4 test, 4 verdict; 163 MB), `logs/dr22_AAAA_OT_BRGBL_*`. Nothing deleted.

### Files

- Plan: `doc-archive/br-gbl/DISPLACED_2X2_PLAN.md`; frozen copy `logs/DISPLACED_2X2_PLAN_as_declared_2026-11-24_2317.md` on WDMac.
- Code: `scratch_local/direct_regression_bdt/dranker.py` (`cand22`, `tune22`, `test22`, `report22`; the earlier
  commands unchanged), `run_dr22.sh`.
- WDMac `eval/`: `dr22_AAAA_OT_BRGBL_<ranker>_g_<size>_cand_{val,test}.npz`, `..._tune.json`, `..._test.json`,
  `..._verdict.json`. WDMac `logs/`: `dr22_AAAA_OT_BRGBL_<ranker>_<size>_{cand_val,tune,cand_test,test,report}.log`,
  `dr22_AAAA_OT_BRGBL_run.log`, `dr22_AAAA_OT_BRGBL_{val,test}.done`.

## A second inner-surface ranker trained on displaced tracks (2026-11-24, 22:16-22:46 CST)

> **Correction (2026-11-25):** the displaced ranker in this section was trained on, and drew its candidates from, the
> regression-fitted step-1 chain's candidate tables, not the broken-line chain's (a file-selection slip in `dranker.py`).
> On the broken-line chain's candidates the same forests give, for 50 trees × depth 3 with the 20 trees × depth 3 displaced
> ranker (combined test): inner top or second, plus the displaced ranker's top 22.4 / 92.0 (1163) / 557 µm, inner top or second, plus the displaced ranker's top or second 22.4 / 92.1 (1160) / 557, inner top, plus the displaced ranker's top 23.7 / 95.0 (1649) / 537.
> The verdicts stand. See "Outer × inner combinatorics, and what the inner "top, second or skip" option catches".

The physicist's go of 2026-11-24: train a second step-2 (inner-surface) ranker on displaced tracks, running beside the
prompt step-2 ranker on the same fetched candidates, and give its top choice to the final choice as one more
candidate combination. Four inner options on the same tracks, all with outer top: (1) top choice; (2) inner top, second or skip at price 100; (3) inner top, second or skip
plus the displaced candidate; (4) the top choice plus the displaced candidate (two fits). The physicist's hope:
inner top, plus the displaced ranker's top good enough to drop inner top, second or skip back to two fits. The plan, with the classes, sizes, seeds, tuning, success
criteria and deviation classes, was written before any displaced ranker was trained and before any validation
width of the new inner options (`DISPLACED_RANKER_PLAN.md` in this folder; frozen copy
`logs/DISPLACED_RANKER_PLAN_as_declared_2026-11-24_2222.md` on WDMac). Code: `dranker.py`, `run_dr_a.sh`,
`run_dr_b.sh`, `run_dr_c.sh`; numbers: `eval/dr_*`, `logs/dr_*` on WDMac. All results are [M] unless marked.

### Answer first

- **Dropping inner top, second or skip to two fits (inner top, plus the displaced ranker's top as a replacement of inner top, second or skip): not met, for any of the four lines.**
  Inner top, plus the displaced ranker's top matches inner top, second or skip's displaced d0 (combined test, 50 trees × depth 3 prompt side, 20 trees × depth 3
  displaced ranker: 543 ± 49 against 554 ± 54 µm), but it keeps the top choice's prompt behaviour:
  - TTbar prompt z0 +2.5 ± 0.4 µm against inner top, second or skip (allowed: +1.0 µm);
  - prompt z0 95 % width 1,572 against 1,217 µm (1.29 ×; allowed 1.10 ×);
  - TTbar b/c-daughter d0 +1.8 ± 0.7 µm (allowed +1.0 µm); H→ττ prompt z0 +4.0 ± 1.2 µm.
  The other three lines: TTbar prompt z0 +2.4 to +3.3 µm, b/c-daughter d0 +1.2 to +1.9 µm, H→ττ prompt z0 +2.6 to
  +3.6 µm, 95 % width 1.21-1.31 ×; displaced d0 within errors of inner top, second or skip everywhere (−26 to −3 µm).
- **Why:** inner top, second or skip's prompt gain comes from its "second" options, its displaced gain from its "empty" options. The
  displaced candidate supplies only the empty kind: it leaves wrong inner offers out (wrong IL1 offers left out
  48-60 % against 34-36 %), but it does not offer the second-best cluster that repairs a prompt track's wrong top
  choice. A validation-only diagnostic after the test quote (not pre-declared) confirms it: the inner top or second plus the
  displaced candidate is within +0.3-1.2 µm of inner top, second or skip in prompt z0 and 40-77 µm better in displaced d0.
- **inner top, second or skip, plus the displaced ranker's top (10) (inner top, second or skip, plus the displaced ranker's top as an add-on): not met, for any line, but close for the 50 trees × depth 3 prompt side:**
  displaced d0 −37 ± 17 and −40 ± 19 µm (combined; met), at TTbar prompt z0 +0.5 ± 0.2 and +0.4 ± 0.2 µm (inside the
  0.5 µm bound but above 2 paired errors) and b/c-daughter d0 +0.1 ± 0.2 µm. For the 50 trees × depth 4 prompt side
  the displaced gain is not significant (−12 ± 16, −28 ± 16 µm).
- **Inner top, plus the displaced ranker's top as an upgrade of the top-choice form: met for one line of four** (50 trees × depth 3 prompt side,
  20 trees × depth 3 displaced ranker): displaced d0 −323 ± 39 µm combined, prompt z0 +0.2 ± 0.3 µm, b/c-daughter d0
  +0.0 ± 0.4 µm. The three other lines gain as much (−284 to −338 µm) but cost +0.6-1.0 µm of TTbar prompt z0 (bound
  +0.5 µm). The price study's conditional inner threshold gave −121 ± 30 µm on the same tracks for about 50 LUTs.
- **The DSP saving is smaller than hoped and does not change the board count [E]:** inner top, plus the displaced ranker's top needs about 1,410 DSPs
  per unit at the largest pattern (two fits and **two** χ² values: the top choice needs its χ² once it has a rival),
  against 2,220 for inner top, second or skip: a saving of about 810, not 1,700. It adds 72k LUTs (20 trees × depth 3 displaced
  forests), and LUTs, not DSPs, bind the recommended selection on both devices, so the units per board stay the same.
- **Recommendation: keep the inner top, second or skip at price 100.** Do not drop it to two fits; do not add the displaced
  candidate to it on this evidence (+161k LUTs and +700 DSPs for −40 µm displaced d0 at a prompt z0 cost just over the
  declared bound). If a cheaper fit stage is wanted, the next candidate is the inner top or second plus the displaced
  candidate (about the same DSPs as inner top, plus the displaced ranker's top), which needs its own pre-declared test.

### What was built

**The training class and sample** (training files only; prompt side 50 trees × depth 3; `eval/dr_look_rkmx_out_d3_n50c_g.json`):

| class (TTbar training files) | tracks | own IL1 cluster | no own cluster on any inner surface | production radius 1-5 mm / 5-20 mm / 2-5 cm / > 5 cm |
|---|---|---|---|---|
| prompt (≤ 1 mm) | 81,591 | 96 % | 0.1 % | — |
| b/c-hadron daughters | 3,554 (2,957 above 1 mm) | 94 % | 0.5 % | 39 / 38 / 6 / 0.6 % |
| displaced (> 1 mm), all | 9,942 | 45 % | 34 % | 21 / 19 / 16 / 45 % |
| **displaced (> 1 mm), not b/c: the training class** | **6,985** | **24 %** | **49 %** | 10 / 8 / 19 / 64 % |

- **Sample:** matched tracks with production radius above 1 mm that are **not** b/c-hadron daughters (TTbar 6,985 +
  H→ττ 2,145 = 9,130 tracks), every candidate in their inner-surface slots (54,333 on IL1, 14,237 on IL2, 27,954 on
  ID1, 13,613 on ID2), label = own cluster. Truth enters only as label and class.
- **b/c-hadron daughters excluded (pre-declared):** on the inner surfaces they behave like prompt tracks (94 % own
  IL1 cluster against 24 % in the training class), they are 30 % of the TTbar displaced class, and the price study
  showed what happens when they are treated like far-displaced tracks. They stay in the prompt ranker's sample
  (unchanged). τ daughters and other short-lived non-b/c decays stay in the training class (10 % at 1-5 mm).
- **Inputs:** exactly the prompt step-2 ranker's (`partb.feats2`); the same fetched candidates (the prompt chain's
  cand2 tables); no new projection or window.
- **Forests:** one per inner surface, the prompt step-2 parameters (hist, max_bin 256, eta 0.3, min_child_weight 20,
  subsample 0.8, binary logistic, 3 threads); sizes 20 trees × depth 3 and 50 trees × depth 3 beside the
  50 trees × depth 3 prompt side; 20 trees × depth 3 and 50 trees × depth 4 beside the 50 trees × depth 4 prompt side.
- **The displaced candidate:** outer surfaces as the top choice; on each inner surface the displaced ranker's
  top-scoring candidate if its score is at least t_d, else empty. Surfaces left empty = inner surfaces where the
  prompt top choice (0.1) has a cluster and the displaced candidate has none. Its own price P_d per such surface;
  the nine others keep 100. Choice: lowest χ² + price × (surfaces left empty) over all candidates; ties to the
  earlier candidate, so a displaced candidate identical to the top choice never wins.

**Consistency checks [M].**
- The nine combinations, the displaced choice and the track tables are aligned by (file, event index, track index),
  asserted in the code (all from the same per-file tables; no cross-source pairing).
- Inner top and inner top, second or skip on the test files equal the stored reported-chain estimates (`fu5_est_rkmx_out_d4_n50c_1full.npz`):
  largest difference 0.0. For 50 trees × depth 3 they equal the price study's lines (TTbar 21.9 / 91.6 / 499 µm).
- A displaced candidate identical to the top choice changes nothing (asserted).

### The trials (validation log-loss on the training class's candidates; not a width) [M]

| prompt side | displaced ranker | seed 1 / 2 / 3 | discarded | deployed | prompt ranker on the same candidates | split nodes IL1 / IL2 / ID1 / ID2 |
|---|---|---|---|---|---|---|
| 50 trees × depth 3 | 20 trees × depth 3 | 0.0973 / 0.0985 / 0.0996 | seed 3 (1.07 % above the median) | seed 1 | 0.1069 | 119 / 119 / 133 / 131 |
| 50 trees × depth 3 | 50 trees × depth 3 | 0.0894 / 0.0902 / 0.0905 | — | seed 1 | 0.1069 | 267 / 261 / 299 / 283 |
| 50 trees × depth 4 | 20 trees × depth 3 | 0.0987 / 0.1003 / 0.1000 | — | seed 1 | 0.0999 | 121 / 122 / 130 / 127 |
| 50 trees × depth 4 | 50 trees × depth 4 | 0.0878 / 0.0888 / 0.0894 | — | seed 1 | 0.0999 | 409 / 414 / 475 / 477 |

- The displaced forests describe their population better than the prompt forests do (log-loss 0.088-0.099 against
  0.100-0.107), mostly by scoring wrong offers lower. **They rank the own cluster first no more often** (validation,
  training-class tracks with an own cluster in the slots: IL1 95.5-97.3 % against 97.1-97.3 %, IL2 97.2-97.8 %
  against 98.7-98.8 %, ID2 94.5-96.0 % against 94.6-94.7 %): they learn from 9,130 tracks, the prompt forests from
  about 120,000.
- The forests are sparser than the prompt forests of the same size (small sample, min_child_weight 20), hence the
  lower LUTs below. Each training took about 3 s.

### Validation (TTbar 8 + H→ττ 4): the picks [M]

Rule (declared): inner top, second or skip, plus the displaced ranker's top admissible if prompt z0 and b/c-daughter d0 are at most +0.3 µm above inner top, second or skip; inner top, plus the displaced ranker's top the
same against inner top; pick = smallest displaced d0 core; grid t_d ∈ {0.1, 0.2, 0.3, 0.5, 0.7}, P_d ∈ {0, 4, 9.21,
16, 30, 50, 100}. No pick lay on the edge of the t_d grid. Combined validation set, µm:

| prompt side | displaced ranker | inner top, second or skip, plus the displaced ranker's top pick (admissible / 35) | change against inner top, second or skip: prompt z0 / b/c d0 / displaced d0 | inner top, plus the displaced ranker's top pick (admissible / 35) | change against inner top | inner top, plus the displaced ranker's top against inner top, second or skip: prompt z0 / displaced d0 |
|---|---|---|---|---|---|---|
| 50 trees × depth 3 | 20 trees × depth 3 | t_d 0.2, P_d 50 (6) | +0.2 ± 0.3 / −0.0 ± 0.4 / −35 ± 27 | t_d 0.3, P_d 30 (12) | −0.2 ± 0.4 / +0.1 ± 0.8 / −389 ± 58 | +2.4 / −14 |
| 50 trees × depth 3 | 50 trees × depth 3 | t_d 0.2, P_d 50 (7) | +0.2 ± 0.2 / +0.0 ± 0.4 / −35 ± 27 | t_d 0.3, P_d 16 (14) | +0.1 ± 0.4 / +0.3 ± 0.9 / −425 ± 66 | +2.8 / −50 |
| 50 trees × depth 4 | 20 trees × depth 3 | t_d 0.3, P_d 50 (11) | +0.2 ± 0.2 / −0.1 ± 0.4 / −71 ± 29 | t_d 0.5, P_d 50 (11) | +0.2 ± 0.4 / +0.3 ± 0.7 / −335 ± 58 | +1.8 / −49 |
| 50 trees × depth 4 | 50 trees × depth 4 | t_d 0.3, P_d 50 (11) | +0.3 ± 0.2 / −0.2 ± 0.4 / −75 ± 30 | t_d 0.3, P_d 30 (15) | −0.2 ± 0.4 / +0.3 ± 0.6 / −350 ± 62 | +1.4 / −64 |

- **Every pick uses an own price below 100.** At P_d = 100 (no own price) the displaced candidate seldom beats the
  nine combinations (inner top, second or skip, plus the displaced ranker's top: displaced d0 −5 to +8 µm against inner top, second or skip), because a surface it leaves empty costs as
  much as inner top, second or skip's own empty options. For inner top, plus the displaced ranker's top at P_d = 100: prompt z0 −0.4 to −1.0 µm against inner top, displaced
  d0 −302 to −343 µm.
- Validation already showed the prompt cost of inner top, plus the displaced ranker's top against inner top, second or skip (+1.4 to +2.8 µm); the replacement criterion was
  declared on the test files only, so it was carried to the test as declared.
- Full curves: `logs/dr_tune_<ranker>_<size>.log`, `eval/dr_tune_<ranker>_g_<size>.json`.

### Test files, quoted once [M]

Core width ± error (prompt z0: 95 % width in brackets), µm. For H→ττ the first column is prompt d0 (25 b/c
daughters). TTbar test: 33,506 prompt, 1,429 b/c daughters, 4,060 displaced, 2,868 displaced not b/c. Rates from the
kept combination: own cluster kept on IL1, wrong IL1 offers left out, own IL1 top choices dropped (left empty) and
replaced (by another cluster), the χ² tail share (kept combination's χ² probability below 1 %, matched tracks), and
how often the displaced candidate wins, per class ("displaced" includes the b/c daughters above 1 mm; the training
class in brackets).

**Prompt side 50 trees × depth 3 (the recommended selection).** Picks: with the 20 trees × depth 3 displaced ranker
inner top, second or skip, plus the displaced ranker's top t_d 0.2, P_d 50, inner top, plus the displaced ranker's top t_d 0.3, P_d 30; with 50 trees × depth 3, inner top, second or skip, plus the displaced ranker's top t_d 0.2, P_d 50, inner top, plus the displaced ranker's top t_d 0.3,
P_d 16.

| sample | inner option (outer top) | b/c-daughter d0 (H→ττ: prompt d0) | prompt z0 (95 %) | displaced d0 | prompt d0 | displaced, not b/c, d0 | own IL1 kept | wrong IL1 left out | own IL1 dropped | own IL1 replaced | χ² tail | displaced candidate wins: prompt / b/c / displaced (not b/c) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| TTbar | seedlessRefit | 19.8 ± 0.7 | 89.4 ± 1.1 (1502) | 365 ± 49 | 36.3 ± 0.2 | 1127 ± 86 |  | | | |  |  |
| TTbar | inner top | 23.9 ± 1.4 | 94.1 ± 1.1 (1667) | 800 ± 72 | 39.0 ± 0.3 | 2029 ± 137 | 0.937 | 0.0 % | 0.0 % | 0.0 % | 21.8 % |  |
| TTbar | inner top, second or skip | 21.9 ± 1.1 | 91.6 ± 1.1 (1217) | 499 ± 54 | 38.1 ± 0.3 | 1490 ± 127 | 0.932 | 36.1 % | 1.0 % | 0.4 % | 17.4 % |  |
| TTbar | inner top, second or skip, plus the displaced ranker's top (20 trees × depth 3) | 22.0 ± 1.0 | 92.1 ± 1.0 (1269) | 470 ± 49 | 38.1 ± 0.3 | 1374 ± 131 | 0.929 | 48.1 % | 1.4 % | 0.4 % | 16.6 % | 7.7 / 6.6 / 17.5 (21.9) % |
| TTbar | inner top, plus the displaced ranker's top (20 trees × depth 3) | 23.7 ± 1.4 | 94.1 ± 1.0 (1572) | 494 ± 52 | 39.0 ± 0.3 | 1345 ± 128 | 0.920 | 53.9 % | 2.0 % | 0.0 % | 17.1 % | 12.9 / 12.3 / 25.9 (31.5) % |
| TTbar | inner top, second or skip, plus the displaced ranker's top (50 trees × depth 3) | 22.0 ± 1.1 | 92.0 ± 1.0 (1261) | 465 ± 48 | 38.1 ± 0.3 | 1337 ± 132 | 0.929 | 48.8 % | 1.4 % | 0.3 % | 16.5 % | 7.2 / 6.7 / 18.2 (22.9) % |
| TTbar | inner top, plus the displaced ranker's top (50 trees × depth 3) | 23.7 ± 1.4 | 94.9 ± 1.1 (1583) | 477 ± 54 | 39.2 ± 0.3 | 1334 ± 129 | 0.917 | 60.1 % | 2.3 % | 0.0 % | 16.5 % | 13.1 / 12.5 / 28.5 (35.0) % |
| H→ττ | seedlessRefit | 37.3 ± 0.6 | 92.0 ± 2.4 (1477) | 741 ± 132 | 37.3 ± 0.6 | 772 ± 131 |  | | | |  |  |
| H→ττ | inner top | 39.4 ± 0.6 | 97.8 ± 2.7 (1747) | 1291 ± 263 | 39.4 ± 0.6 | 1449 ± 261 | 0.940 | 0.0 % | 0.0 % | 0.0 % | 21.4 % |  |
| H→ττ | inner top, second or skip | 38.6 ± 0.5 | 95.1 ± 2.6 (1243) | 855 ± 225 | 38.6 ± 0.5 | 914 ± 237 | 0.931 | 35.4 % | 1.3 % | 0.6 % | 16.7 % |  |
| H→ττ | inner top, second or skip, plus the displaced ranker's top (20 trees × depth 3) | 38.5 ± 0.6 | 94.8 ± 2.7 (1241) | 802 ± 222 | 38.5 ± 0.6 | 841 ± 237 | 0.930 | 43.5 % | 1.5 % | 0.5 % | 15.8 % | 7.6 / 8.0 / 18.6 (19.0) % |
| H→ττ | inner top, plus the displaced ranker's top (20 trees × depth 3) | 39.6 ± 0.5 | 99.0 ± 2.7 (1493) | 803 ± 202 | 39.6 ± 0.5 | 846 ± 218 | 0.921 | 49.8 % | 2.1 % | 0.0 % | 16.9 % | 13.0 / 8.0 / 25.7 (26.2) % |
| H→ττ | inner top, second or skip, plus the displaced ranker's top (50 trees × depth 3) | 38.4 ± 0.6 | 94.5 ± 2.7 (1180) | 755 ± 199 | 38.4 ± 0.6 | 819 ± 216 | 0.930 | 42.6 % | 1.4 % | 0.5 % | 15.8 % | 7.0 / 0.0 / 18.9 (19.3) % |
| H→ττ | inner top, plus the displaced ranker's top (50 trees × depth 3) | 39.7 ± 0.6 | 98.6 ± 2.7 (1428) | 813 ± 199 | 39.7 ± 0.6 | 867 ± 209 | 0.920 | 51.7 % | 2.3 % | 0.0 % | 16.5 % | 13.2 / 4.0 / 28.1 (28.7) % |
| combined | seedlessRefit | 19.8 ± 0.8 | 89.8 ± 1.1 (1492) | 418 ± 54 | 36.4 ± 0.2 | 1040 ± 72 |  | | | |  |  |
| combined | inner top | 23.6 ± 1.3 | 94.7 ± 1.2 (1675) | 866 ± 72 | 39.0 ± 0.3 | 1899 ± 125 | 0.938 | 0.0 % | 0.0 % | 0.0 % | 21.7 % |  |
| combined | inner top, second or skip | 21.9 ± 1.0 | 92.1 ± 1.2 (1194) | 554 ± 54 | 38.2 ± 0.3 | 1372 ± 106 | 0.932 | 35.9 % | 1.1 % | 0.5 % | 17.3 % |  |
| combined | inner top, second or skip, plus the displaced ranker's top (20 trees × depth 3) | 22.0 ± 1.0 | 92.5 ± 1.1 (1249) | 517 ± 48 | 38.2 ± 0.3 | 1272 ± 109 | 0.929 | 47.3 % | 1.4 % | 0.4 % | 16.4 % | 7.6 / 6.7 / 17.7 (21.3) % |
| combined | inner top, plus the displaced ranker's top (20 trees × depth 3) | 23.6 ± 1.2 | 94.9 ± 1.2 (1568) | 543 ± 49 | 39.1 ± 0.3 | 1259 ± 103 | 0.920 | 53.2 % | 2.0 % | 0.0 % | 17.1 % | 12.9 / 12.2 / 25.9 (30.5) % |
| combined | inner top, second or skip, plus the displaced ranker's top (50 trees × depth 3) | 21.9 ± 1.1 | 92.4 ± 1.1 (1225) | 514 ± 48 | 38.2 ± 0.3 | 1239 ± 110 | 0.929 | 47.7 % | 1.4 % | 0.4 % | 16.4 % | 7.1 / 6.6 / 18.3 (22.2) % |
| combined | inner top, plus the displaced ranker's top (50 trees × depth 3) | 23.7 ± 1.2 | 95.5 ± 1.2 (1561) | 529 ± 52 | 39.2 ± 0.3 | 1258 ± 105 | 0.917 | 58.6 % | 2.3 % | 0.0 % | 16.5 % | 13.1 / 12.4 / 28.5 (33.8) % |

Changes against inner top, second or skip on the same tracks, with the paired error (prompt side 50 trees × depth 3), µm: b/c-daughter
d0 (H→ττ: prompt d0) / prompt z0 / displaced d0 / prompt d0 / displaced not b/c d0:

| inner option (outer top) | TTbar | H→ττ | combined |
|---|---|---|---|
| inner top | +2.0 ± 0.7 / +2.5 ± 0.5 / +301 ± 39 / +0.9 ± 0.1 / +539 ± 78 | +0.8 ± 0.3 / +2.7 ± 1.0 / +435 ± 138 / +0.8 ± 0.3 / +535 ± 136 | +1.8 ± 0.7 / +2.5 ± 0.4 / +312 ± 39 / +0.8 ± 0.1 / +528 ± 69 |
| inner top, second or skip, plus the displaced ranker's top (20 trees × depth 3) | +0.1 ± 0.2 / +0.5 ± 0.2 / −29 ± 19 / +0.1 ± 0.0 / −116 ± 43 | −0.1 ± 0.1 / −0.3 ± 0.5 / −53 ± 50 / −0.1 ± 0.1 / −74 ± 59 | +0.1 ± 0.2 / +0.3 ± 0.2 / −37 ± 17 / +0.0 ± 0.0 / −99 ± 35 |
| inner top, plus the displaced ranker's top (20 trees × depth 3) | +1.8 ± 0.7 / +2.5 ± 0.4 / −5 ± 24 / +0.9 ± 0.1 / −145 ± 56 | +1.0 ± 0.2 / +4.0 ± 1.2 / −52 ± 95 / +1.0 ± 0.2 / −68 ± 106 | +1.8 ± 0.7 / +2.7 ± 0.4 / −12 ± 23 / +0.9 ± 0.1 / −113 ± 45 |
| inner top, second or skip, plus the displaced ranker's top (50 trees × depth 3) | +0.1 ± 0.2 / +0.4 ± 0.2 / −34 ± 20 / +0.1 ± 0.1 / −153 ± 40 | −0.2 ± 0.1 / −0.5 ± 0.5 / −100 ± 74 / −0.2 ± 0.1 / −95 ± 81 | +0.1 ± 0.2 / +0.3 ± 0.2 / −40 ± 19 / +0.0 ± 0.0 / −133 ± 36 |
| inner top, plus the displaced ranker's top (50 trees × depth 3) | +1.9 ± 0.7 / +3.3 ± 0.4 / −22 ± 26 / +1.1 ± 0.1 / −156 ± 56 | +1.1 ± 0.3 / +3.6 ± 1.1 / −43 ± 94 / +1.1 ± 0.3 / −47 ± 106 | +1.8 ± 0.7 / +3.4 ± 0.4 / −26 ± 25 / +1.0 ± 0.1 / −113 ± 44 |

Inner top, plus the displaced ranker's top against inner top (prompt z0 / b/c-daughter d0 (H→ττ: prompt d0) / displaced d0), µm:

| displaced ranker | TTbar | H→ττ | combined |
|---|---|---|---|
| 20 trees × depth 3 | −0.0 ± 0.4 / −0.1 ± 0.5 / −306 ± 42 | +1.3 ± 1.0 / +0.2 ± 0.2 / −488 ± 151 | +0.2 ± 0.3 / +0.0 ± 0.4 / −323 ± 39 |
| 50 trees × depth 3 | +0.7 ± 0.3 / −0.1 ± 0.5 / −323 ± 43 | +0.9 ± 0.9 / +0.3 ± 0.2 / −478 ± 142 | +0.8 ± 0.3 / +0.1 ± 0.5 / −338 ± 39 |

**Prompt side 50 trees × depth 4 (best resolution).** Picks: with the 20 trees × depth 3 displaced ranker inner top, second or skip, plus the displaced ranker's top
t_d 0.3, P_d 50, inner top, plus the displaced ranker's top t_d 0.5, P_d 50; with 50 trees × depth 4, inner top, second or skip, plus the displaced ranker's top t_d 0.3, P_d 50, inner top, plus the displaced ranker's top t_d 0.3, P_d 30.

| sample | inner option (outer top) | b/c-daughter d0 (H→ττ: prompt d0) | prompt z0 (95 %) | displaced d0 | prompt d0 | displaced, not b/c, d0 | own IL1 kept | wrong IL1 left out | own IL1 dropped | own IL1 replaced | χ² tail | displaced candidate wins: prompt / b/c / displaced (not b/c) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| TTbar | inner top | 22.8 ± 1.3 | 92.8 ± 1.1 (1335) | 756 ± 77 | 38.5 ± 0.3 | 1874 ± 136 | 0.941 | 0.0 % | 0.0 % | 0.0 % | 21.0 % |  |
| TTbar | inner top, second or skip | 21.5 ± 1.0 | 91.0 ± 1.0 (1041) | 468 ± 49 | 37.8 ± 0.3 | 1367 ± 120 | 0.935 | 34.3 % | 1.0 % | 0.4 % | 17.3 % |  |
| TTbar | inner top, second or skip, plus the displaced ranker's top (20 trees × depth 3) | 21.4 ± 1.0 | 91.5 ± 1.0 (1127) | 472 ± 50 | 37.9 ± 0.3 | 1319 ± 122 | 0.931 | 45.5 % | 1.5 % | 0.3 % | 16.2 % | 7.4 / 7.0 / 16.1 (19.7) % |
| TTbar | inner top, plus the displaced ranker's top (20 trees × depth 3) | 22.8 ± 1.3 | 93.8 ± 1.2 (1368) | 477 ± 56 | 38.5 ± 0.3 | 1395 ± 130 | 0.925 | 47.9 % | 1.8 % | 0.0 % | 16.9 % | 11.4 / 11.0 / 21.0 (25.0) % |
| TTbar | inner top, second or skip, plus the displaced ranker's top (50 trees × depth 4) | 21.5 ± 1.0 | 91.5 ± 1.0 (1109) | 451 ± 47 | 37.9 ± 0.3 | 1306 ± 125 | 0.931 | 46.4 % | 1.4 % | 0.3 % | 16.2 % | 7.2 / 7.3 / 16.1 (19.8) % |
| TTbar | inner top, plus the displaced ranker's top (50 trees × depth 4) | 22.7 ± 1.3 | 93.4 ± 1.1 (1261) | 475 ± 50 | 38.4 ± 0.3 | 1356 ± 132 | 0.926 | 50.9 % | 1.7 % | 0.0 % | 17.1 % | 12.2 / 11.8 / 21.8 (26.0) % |
| H→ττ | inner top | 38.6 ± 0.6 | 94.8 ± 2.5 (1126) | 1151 ± 234 | 38.6 ± 0.6 | 1226 ± 237 | 0.945 | 0.0 % | 0.0 % | 0.0 % | 20.2 % |  |
| H→ττ | inner top, second or skip | 38.3 ± 0.6 | 93.7 ± 2.5 (1019) | 800 ± 236 | 38.3 ± 0.6 | 865 ± 250 | 0.935 | 33.5 % | 1.2 % | 0.4 % | 16.4 % |  |
| H→ττ | inner top, second or skip, plus the displaced ranker's top (20 trees × depth 3) | 38.4 ± 0.6 | 94.7 ± 2.5 (1026) | 748 ± 234 | 38.4 ± 0.6 | 768 ± 252 | 0.932 | 44.5 % | 1.6 % | 0.3 % | 15.5 % | 7.6 / 8.0 / 18.8 (19.0) % |
| H→ττ | inner top, plus the displaced ranker's top (20 trees × depth 3) | 39.0 ± 0.6 | 96.3 ± 2.7 (1282) | 755 ± 236 | 39.0 ± 0.6 | 800 ± 255 | 0.926 | 46.7 % | 2.0 % | 0.0 % | 16.2 % | 11.6 / 16.0 / 23.1 (23.3) % |
| H→ττ | inner top, second or skip, plus the displaced ranker's top (50 trees × depth 4) | 38.4 ± 0.6 | 94.3 ± 2.7 (1053) | 755 ± 226 | 38.4 ± 0.6 | 778 ± 241 | 0.932 | 45.1 % | 1.7 % | 0.3 % | 15.4 % | 7.6 / 4.0 / 18.9 (19.3) % |
| H→ττ | inner top, plus the displaced ranker's top (50 trees × depth 4) | 39.0 ± 0.6 | 96.4 ± 2.6 (1202) | 763 ± 236 | 39.0 ± 0.6 | 817 ± 243 | 0.928 | 49.5 % | 1.8 % | 0.0 % | 16.4 % | 12.2 / 8.0 / 24.4 (24.8) % |
| combined | inner top | 22.7 ± 1.2 | 93.2 ± 1.2 (1310) | 803 ± 72 | 38.5 ± 0.3 | 1733 ± 129 | 0.942 | 0.0 % | 0.0 % | 0.0 % | 20.8 % |  |
| combined | inner top, second or skip | 21.4 ± 1.0 | 91.3 ± 1.2 (1037) | 523 ± 51 | 37.8 ± 0.3 | 1265 ± 100 | 0.935 | 34.1 % | 1.0 % | 0.4 % | 17.1 % |  |
| combined | inner top, second or skip, plus the displaced ranker's top (20 trees × depth 3) | 21.3 ± 1.0 | 92.2 ± 1.1 (1110) | 511 ± 48 | 38.0 ± 0.3 | 1218 ± 101 | 0.931 | 45.4 % | 1.5 % | 0.3 % | 16.1 % | 7.5 / 7.0 / 16.5 (19.5) % |
| combined | inner top, plus the displaced ranker's top (20 trees × depth 3) | 22.7 ± 1.2 | 94.2 ± 1.2 (1340) | 519 ± 53 | 38.6 ± 0.3 | 1295 ± 108 | 0.925 | 47.7 % | 1.8 % | 0.0 % | 16.8 % | 11.4 / 11.1 / 21.3 (24.7) % |
| combined | inner top, second or skip, plus the displaced ranker's top (50 trees × depth 4) | 21.4 ± 1.0 | 91.9 ± 1.1 (1097) | 495 ± 47 | 37.9 ± 0.3 | 1208 ± 102 | 0.931 | 46.1 % | 1.5 % | 0.3 % | 16.1 % | 7.3 / 7.3 / 16.5 (19.7) % |
| combined | inner top, plus the displaced ranker's top (50 trees × depth 4) | 22.6 ± 1.2 | 93.9 ± 1.2 (1256) | 515 ± 50 | 38.5 ± 0.3 | 1275 ± 107 | 0.927 | 50.7 % | 1.7 % | 0.0 % | 17.0 % | 12.2 / 11.8 / 22.2 (25.8) % |

(seedlessRefit as in the first table.)

Changes against inner top, second or skip (prompt side 50 trees × depth 4), µm, the same columns:

| inner option (outer top) | TTbar | H→ττ | combined |
|---|---|---|---|
| inner top | +1.3 ± 0.7 / +1.8 ± 0.4 / +288 ± 43 / +0.7 ± 0.1 / +507 ± 77 | +0.3 ± 0.3 / +1.1 ± 1.1 / +350 ± 126 / +0.3 ± 0.3 / +362 ± 122 | +1.3 ± 0.7 / +1.8 ± 0.4 / +280 ± 41 / +0.6 ± 0.1 / +468 ± 71 |
| inner top, second or skip, plus the displaced ranker's top (20 trees × depth 3) | −0.0 ± 0.3 / +0.5 ± 0.2 / +4 ± 16 / +0.1 ± 0.1 / −47 ± 35 | +0.1 ± 0.1 / +1.0 ± 0.6 / −52 ± 73 / +0.1 ± 0.1 / −96 ± 78 | −0.0 ± 0.3 / +0.8 ± 0.2 / −12 ± 16 / +0.1 ± 0.1 / −48 ± 32 |
| inner top, plus the displaced ranker's top (20 trees × depth 3) | +1.4 ± 0.7 / +2.8 ± 0.4 / +8 ± 22 / +0.8 ± 0.1 / +29 ± 48 | +0.7 ± 0.3 / +2.6 ± 1.1 / −45 ± 78 / +0.7 ± 0.3 / −65 ± 78 | +1.3 ± 0.6 / +2.8 ± 0.4 / −3 ± 22 / +0.8 ± 0.1 / +29 ± 41 |
| inner top, second or skip, plus the displaced ranker's top (50 trees × depth 4) | +0.1 ± 0.2 / +0.5 ± 0.2 / −17 ± 16 / +0.1 ± 0.1 / −61 ± 35 | +0.0 ± 0.1 / +0.6 ± 0.5 / −45 ± 63 / +0.0 ± 0.1 / −86 ± 66 | +0.0 ± 0.2 / +0.6 ± 0.2 / −28 ± 16 / +0.1 ± 0.1 / −58 ± 31 |
| inner top, plus the displaced ranker's top (50 trees × depth 4) | +1.2 ± 0.7 / +2.4 ± 0.4 / +6 ± 20 / +0.6 ± 0.1 / −10 ± 51 | +0.7 ± 0.2 / +2.7 ± 1.1 / −37 ± 75 / +0.7 ± 0.2 / −47 ± 84 | +1.2 ± 0.6 / +2.5 ± 0.4 / −8 ± 19 / +0.6 ± 0.1 / +10 ± 40 |

Inner top, plus the displaced ranker's top against inner top (50 trees × depth 4 prompt side): 20 trees × depth 3 displaced ranker, combined prompt z0
+1.0 ± 0.3 / b/c d0 +0.0 ± 0.3 / displaced d0 −284 ± 38 µm (TTbar prompt z0 +1.0 ± 0.3, H→ττ +1.5 ± 0.6);
50 trees × depth 4: +0.7 ± 0.3 / −0.1 ± 0.4 / −288 ± 40 (TTbar +0.6 ± 0.3, H→ττ +1.6 ± 0.7).

Full tables: `logs/dr_report_<ranker>_<size>.md`, `logs/dr_test_<ranker>_<size>.log`, `eval/dr_test_<ranker>_g_<size>.json`.

### Verdicts against the pre-declared criteria

The add-on criterion (inner top, second or skip, plus the displaced ranker's top, against inner top, second or skip): TTbar b/c d0 and prompt z0 each ≤ +2 paired errors and ≤ +0.5 µm, H→ττ prompt z0
≤ +2 paired errors, combined displaced d0 better by more than 2 paired errors. The upgrade criterion (inner top, plus the displaced ranker's top, against inner top): the same.
The replacement criterion (inner top, plus the displaced ranker's top, against inner top, second or skip): TTbar b/c d0, TTbar and H→ττ prompt z0 each ≤ +1.0 µm, TTbar prompt z0 95 % width
≤ 1.10 ×, combined displaced d0 not worse by more than 2 paired errors.

| prompt side | displaced ranker | add-on: inner top, second or skip, plus the displaced ranker's top | upgrade: inner top, plus the displaced ranker's top, against inner top | replacement: inner top, plus the displaced ranker's top, against inner top, second or skip |
|---|---|---|---|---|
| 50 trees × depth 3 | 20 trees × depth 3 | **not met**: TTbar prompt z0 +0.50 ± 0.20 (2.5 errors; 0.5 µm bound held); displaced −37 ± 17 met | **met**: −323 ± 39 displaced; prompt z0 −0.0 ± 0.4; b/c −0.1 ± 0.5 | **not met**: b/c +1.85, prompt z0 +2.50, H→ττ +3.98 µm, 95 % width 1.29 ×; displaced −12 ± 23 held |
| 50 trees × depth 3 | 50 trees × depth 3 | **not met**: TTbar prompt z0 +0.42 ± 0.20 (2.1 errors); displaced −40 ± 19 met | not met: TTbar prompt z0 +0.72 ± 0.33 | **not met**: b/c +1.86, prompt z0 +3.27, H→ττ +3.58, 1.30 ×; displaced −26 ± 25 held |
| 50 trees × depth 4 | 20 trees × depth 3 | not met: prompt z0 +0.53 ± 0.21; displaced −12 ± 16 | not met: TTbar prompt z0 +0.98 ± 0.35; H→ττ +1.51 ± 0.65 | not met: b/c +1.37, prompt z0 +2.81, H→ττ +2.62, 1.31 × |
| 50 trees × depth 4 | 50 trees × depth 4 | not met: prompt z0 +0.51 ± 0.19; displaced −28 ± 16 | not met: TTbar prompt z0 +0.59 ± 0.30; H→ττ +1.63 ± 0.72 | not met: b/c +1.20, prompt z0 +2.42, H→ττ +2.74, 1.21 × |

**Overall, as declared: "drop inner top, second or skip" is not supported (C not met on any line); "inner top, second or skip, plus the displaced ranker's top (10)" is not supported (A
not met on any line); inner top, plus the displaced ranker's top as an upgrade of the top-choice form is met on one line of four** (and it is the line
with the cheaper displaced forest). Per-line verdicts: `eval/dr_verdict_<ranker>_g_<size>.json`. With 12 verdict
lines, the one "met" is weaker evidence than it would be alone; the other three upgrade lines gain as much displaced d0
(−284 to −338 µm) and fail only on +0.6-1.0 µm of TTbar prompt z0.

### Why inner top, plus the displaced ranker's top cannot replace inner top, second or skip [M; validation only, a diagnostic after the test quote, not pre-declared]

The inner top or second (best / second on the two innermost used inner surfaces, no empty option) alone and with the
displaced candidate at the frozen (t_d, P_d); combined validation set; no choice was made from it
(`dranker.py extra`, `eval/dr_extra22_<ranker>_g_<size>_val.json`). Change against inner top, second or skip, µm (prompt z0 /
b/c-daughter d0 / displaced d0):

| prompt side | displaced ranker (t_d, P_d of inner top, plus the displaced ranker's top) | inner top, plus the displaced ranker's top | inner top or second | inner top or second + displaced candidate |
|---|---|---|---|---|
| 50 trees × depth 3 | 20 trees × depth 3 (0.3, 30) | +2.4 ± 0.5 / +0.2 ± 0.8 / −14 ± 34 | +0.0 ± 0.3 / −1.0 ± 0.7 / +257 ± 48 | +0.5 ± 0.3 / −0.2 ± 0.6 / −40 ± 31 |
| 50 trees × depth 3 | 50 trees × depth 3 (0.3, 16) | +2.8 ± 0.5 / +0.4 ± 0.9 / −50 ± 34 | the same | +1.2 ± 0.4 / +0.1 ± 0.7 / −67 ± 34 |
| 50 trees × depth 4 | 20 trees × depth 3 (0.5, 50) | +1.8 ± 0.5 / +0.5 ± 0.9 / −49 ± 31 | −0.4 ± 0.3 / +0.2 ± 0.6 / +234 ± 51 | +0.3 ± 0.3 / +0.2 ± 0.6 / −67 ± 31 |
| 50 trees × depth 4 | 50 trees × depth 4 (0.3, 30) | +1.4 ± 0.5 / +0.5 ± 0.9 / −64 ± 33 | the same | +0.4 ± 0.4 / +0.1 ± 0.6 / −77 ± 34 |

- **Inner top, second or skip's two gains come from different options.** The second-best options (inner top or second) carry its prompt gain:
  inner top or second equals inner top, second or skip in prompt z0 and is 234-257 µm worse in displaced d0. The empty options carry its
  displaced gain.
- **The displaced candidate does the empty options' work, and more of it:** inner top, plus the displaced ranker's top leaves 48-60 % of wrong IL1
  offers out (inner top, second or skip: 34-36 %) and its displaced d0 equals inner top, second or skip's; for the training class (displaced, not b/c)
  it is 113 µm better (50 trees × depth 3 prompt side, combined test). It cannot repair a prompt track whose top
  choice is wrong, because its own top choice is usually the same cluster (identical to the top choice for 53-74 %
  of tracks on validation, and it ranks the own cluster first no more often than the prompt forests).
- **Inner top or second plus the displaced candidate** comes within +0.3-0.5 µm of inner top, second or skip in prompt z0 at P_d 30-50
  (+1.2 µm at P_d 16) and beats it by 40-77 µm in displaced d0, on validation, at about the same DSPs as inner top, plus the displaced ranker's top
  (cost table below). It is a candidate for a pre-declared test; it is not one here.

### Cost per unit (2 pipelines) [E]

Basis: the final tables (12 LUTs per trained split node, 24 forests per pipeline in slots 8 / 4 / 8 / 4; fits 10 k and
a χ² n² + n per candidate at the largest pattern k = 8, n = 2k; coefficient sets of 80 fit and 136 χ² coefficients at
18 bits; 360 MHz with each 240 MHz count × 1.5). The displaced forest LUTs are from the deployed trials' node counts
[M nodes].

| chain (prompt side 50 trees × depth 3) | displaced forests: LUTs | other LUTs (fit and choice; displaced top-1 and threshold) | DSPs, fits + χ² | coefficient UltraRAM (per pair of pipelines) | final fit and choice, clocks at 360 MHz | ranking round 2, clocks |
|---|---|---|---|---|---|---|
| inner top | — | 5k | **160** (2 × 80: one fit, no χ²) | 40 | 15-18 | 20-23 |
| inner top, second or skip | — | 10k | **2,220** | 110 | 33-41 | 20-23 |
| inner top, second or skip, plus the displaced ranker's top, 20 trees × depth 3 | **72k** | about 12k + 4-6k | **2,924** (+ 2 × (80 + 272)) | about 218 (+108) | 33-41 (argmin over 10, still 4 levels) | 20-23 (the displaced 17-21 runs beside) |
| inner top, second or skip, plus the displaced ranker's top, 50 trees × depth 3 | **161k** | the same | 2,924 | about 218 | 33-41 | 20-23 |
| inner top, plus the displaced ranker's top, 20 trees × depth 3 | **72k** | about 8k + 4-6k | **1,408** (2 × (80 + 272 + 80 + 272)) | about 216 (two reads with χ² coefficients) | 27-33 (fit 10-12, χ² 7-8, choice 1-2 at 240 MHz) | 20-23 |
| inner top, plus the displaced ranker's top, 50 trees × depth 3 | **161k** | the same | 1,408 | about 216 | 27-33 | 20-23 |
| (diagnostic) inner top or second + displaced, 20 trees × depth 3 | 72k | about 9k + 4-6k | about 1,400 (2 × (348 + 352)) | about 216 | about 30-38 | 20-23 |

With the 50 trees × depth 4 prompt side: displaced forests 72k (20 trees × depth 3) or **255k** (50 trees × depth 4);
ranking round 2 21-24 clocks either way; DSPs, UltraRAM and the final-stage clocks as above.

- **Displaced forest LUTs:** 12 × 2 pipelines × (8 × IL1 + 4 × IL2 + 8 × ID1 + 4 × ID2 split nodes):
  20 trees × depth 3: 72,384 (beside 50 trees × depth 3) and 72,096 (beside 50 trees × depth 4); 50 trees × depth 3:
  160,896; 50 trees × depth 4: 255,264. Lower than the prompt forests of the same size (80k / 196k / 381k): the small
  training sample stops many splits.
- **DSPs: why inner top, plus the displaced ranker's top saves about 810, not about 1,700.** Inner top needs no χ² (one candidate). As soon as there are two
  candidates both need their χ², and at k = 8 each is a full quadratic form of 272 multiplications that shares nothing
  with the other when the surface patterns differ (the displaced candidate's often does). So inner top, plus the displaced ranker's top = 2 × (80 + 272)
  per pipeline = 704, 1,408 per unit, against 2,220. If the two candidates' patterns were forced equal, the outer block
  could be shared (about −156 per pipeline, about 1,100 per unit), but then the displaced candidate could not leave a
  surface empty, which is its whole effect. At the mean pattern (k = 3.7; not a design point) inner top, plus the displaced ranker's top is about 400.
- **Units per board do not change** [E, from the final tables]: the recommended selection is bound by LUTs on both
  devices. On the VP1802 (3 units on 4 interleaved pipelines) inner top, plus the displaced ranker's top instead of inner top, second or skip adds about 150k LUTs
  (52-66 % instead of 48-61 %) and frees about 1,620 DSPs (36-42 % instead of 47-53 %): still 3 units, and 4 units
  would need 77-95 % of the LUTs. On the VU13P (1 unit, 43-51 % LUTs) it is 47-56 %: still 1. The freed DSPs could
  serve the network unpacked; they do not buy a unit.
- **UltraRAM:** the final tables' 40 (top choice) is 20 words of 72 bits (80 fit coefficients) × 2 deep; one read with
  the χ² coefficients is 54 words × 2 deep = 108. Inner top, second or skip's 110 is carried as given; it is about one such read,
  while it makes four pattern reads per track, so it may be low by up to a factor of 4 (not re-derived here).
  UltraRAM never binds (at most 31 % before; +108 is 4.2 % of a VP1802 and 8.4 % of a VU13P).
- **Latency:** inner top, plus the displaced ranker's top is 6-8 clocks (17-22 ns) shorter than inner top, second or skip, inner top, second or skip, plus the displaced ranker's top the same as inner top, second or skip; the displaced
  forest never lengthens ranking round 2 (it is no deeper than the prompt forest beside it).

### Recommendation on dropping inner top, second or skip

**Keep the inner top, second or skip at price 100.** Inner top, plus the displaced ranker's top fails the declared replacement test on every line, by margins far
outside the errors (TTbar prompt z0 +2.4 to +3.3 µm, b/c-daughter d0 +1.2 to +1.9 µm, prompt z0 95 % width 1.21-1.31
×), and the DSP saving (about 810 per unit) buys no unit per board while it costs 72k LUTs. Adding the displaced
candidate to inner top, second or skip (inner top, second or skip, plus the displaced ranker's top) buys about −40 µm of displaced d0 and about −100 to −130 µm for the training class on the
50 trees × depth 3 prompt side, but at +0.4-0.5 µm of prompt z0 (just over the declared 2-error bound), +72-161k LUTs
and +700 DSPs: not recommended on this evidence. For a selection that keeps the top choice (the lean one), inner top, plus the displaced ranker's top is
the largest displaced gain measured so far at no prompt cost (one line met; the price study's conditional threshold
gives a third of it for almost no hardware).

### Choices for the physicist (each with the alternative)

1. **The replacement tolerance.** Declared: +1.0 µm in b/c-daughter d0 and prompt z0, 95 % width at most 1.10 ×.
   Measured: +1.2 to +3.3 µm and 1.21-1.31 ×. Inner top, plus the displaced ranker's top is the top choice for prompt tracks and inner top, second or skip for displaced
   ones; accepting it means accepting the top choice's prompt z0 (+1.8 to +2.6 µm against inner top, second or skip) for 810 DSPs per
   unit that do not change the board count. If the board were DSP-bound (for example the network unpacked on the
   VU13P), the trade would read differently.
2. **The inner top or second plus the displaced candidate** (validation only, not pre-declared): close to inner top, second or skip in prompt
   z0 (+0.3-0.5 µm at P_d 30-50), better in displaced d0 (−40 to −77 µm), about 1,400 DSPs per unit (as inner top, plus the displaced ranker's top) and
   72k LUTs. Your ruling of 2026-11-24 kept inner top or second out because it has no empty option; the displaced candidate gives
   it one. It needs its own pre-declared test. TTbar 9, 10 and H→ττ 5 have now been seen by two displacement studies;
   H→ττ 7 and 8 are still clean but closed by the file rules: your decision.
3. **inner top, second or skip, plus the displaced ranker's top (10) for the recommended selection:** −40 ± 19 µm displaced d0 and −133 ± 36 µm for the training class
   (50 trees × depth 3 displaced ranker) at +0.4 ± 0.2 µm prompt z0, +161k LUTs, +700 DSPs. Not met by 2.1 paired
   errors on prompt z0; the 20 trees × depth 3 ranker gives −37 ± 17 µm for 72k LUTs. Alternative: leave it.
4. **Inner top, plus the displaced ranker's top for the lean selection** (top choice): not run with the lean selection's 20 trees × depth 3 prompt chain
   (about 10 minutes of jobs). Cost against the top choice: +72k LUTs, +1,248 DSPs, +12-15 clocks; the conditional
   inner threshold of the price study costs about 50 LUTs for about a third of the gain.
5. **b/c daughters excluded from the displaced training** (declared). Alternatives: include them as displaced (the
   price study suggests it would cost b/c-daughter d0), or weight them (one more knob, on a validation set with 735
   b/c daughters). Measured here: the displaced candidate wins for 12 % of b/c daughters in inner top, plus the displaced ranker's top and 7 % in inner top, second or skip, plus the displaced ranker's top,
   with b/c-daughter d0 equal to the top choice's (inner top, plus the displaced ranker's top) and to inner top, second or skip's (inner top, second or skip, plus the displaced ranker's top) within ±0.1 µm.
6. **Own price P_d** (declared, tuned): every pick took P_d 16-50, not 100. Without an own price the displaced
   candidate adds nothing to inner top, second or skip (−5 to +8 µm), and inner top, plus the displaced ranker's top keeps a smaller gain (−302 to −343 µm against
   inner top on validation) with better prompt z0 (−0.4 to −1.0 µm against inner top).
7. **Deployed trial:** the single best of 3 by validation log-loss (seed 1 in all four configurations). An average
   of the best 3 would triple the forest LUTs; not tried.
8. **The validation bound (+0.3 µm) was optimistic:** the picks' TTbar test prompt z0 cost came out at +0.4-0.5 µm
   (inner top, second or skip, plus the displaced ranker's top) and up to +1.0 µm (inner top, plus the displaced ranker's top against inner top, 50 trees × depth 4 prompt side), against +0.2-0.3 µm on
   validation. A pick that is the minimum over 35 grid points inherits the validation set's noise (displaced d0
   errors ±27-66 µm). A tighter bound (for example +0.1 µm) or a smaller grid would be the lesson for a next plan.
9. **The cost basis:** inner top, second or skip's carried 110 UltraRAM may be low (see above); the DSPs are worst-case (k = 8).

### Deviations from the plan

- **Minor, documented:** the plan's header first gave its writing time as 22:21-22:35; it was corrected to
  22:16-22:22 before any training (the first frozen copy, with the wrong header and otherwise identical, was replaced
  by `..._2222.md`). Inner top or second diagnostic after the test quote (validation only, not pre-declared, no choice made from
  it). The training-class d0 line was declared as an extra line. Four `extra` runs stopped on an argument error (a
  shell word-splitting slip) and were rerun.
- **Material: none.** No test file entered a choice; the class, candidate, grids, rule and criteria are as written
  before training; no truth and no track-MVA output as an input; the reference chains are unchanged (inner top and inner top, second or skip
  equal the stored estimates).

### Resources [M]

- 46 guarded jobs (`run_guarded.py`: 1.4 GB kill, 12 GB disk floor, one at a time), none killed; the heavy-lane lock
  was checked before every `dranker.py` start (it held a finished job of 2026-11-22, process gone). 3 threads
  (xgboost `nthread` 3, `OMP_NUM_THREADS=3`).
- Peaks: training 0.2-0.4 GB (3 s); the candidate fits 0.91-1.13 GB (69-90 s); tuning 0.76-0.84 GB (24 s); test
  0.62-0.67 GB (5 s); everything else below 0.5 GB.
- Internal disk free 23.4 → 23.3 GB (this study writes only to WDMac). Outputs on WDMac: 73 MB (`eval/dr_*`, 41 files)
  + 2 MB (`models/dr_*`, 48 forests). Nothing deleted except the one superseded plan copy this study had made.

### Files

- Plan: `doc-archive/br-gbl/DISPLACED_RANKER_PLAN.md`; frozen copy `logs/DISPLACED_RANKER_PLAN_as_declared_2026-11-24_2222.md` on WDMac.
- Code (`scratch_local/direct_regression_bdt/`): `dranker.py` (`look`, `train`, `select`, `cand`, `tune`, `test`,
  `report`, `extra`), `run_dr_a.sh` (trials, selection, validation candidates), `run_dr_b.sh` (tuning),
  `run_dr_c.sh` (test, once).
- WDMac `models/`: `dr_<ranker>_g_slots8-4-8-4_d<D>n<N>s<S>_<surface>.ubj` (12 trials × 4 surfaces).
- WDMac `eval/`: `dr_look_rkmx_out_d3_n50c_g.json`; `dr_<ranker>_g_slots8-4-8-4_d<D>n<N>s<S>_train.json`,
  `..._d<D>n<N>_deployed.json`; `dr_cand_<ranker>_g_<size>_{val,test}.npz`; `dr_tune_<ranker>_g_<size>.json`;
  `dr_test_<ranker>_g_<size>.json`; `dr_verdict_<ranker>_g_<size>.json`; `dr_extra22_<ranker>_g_<size>_val.json`.
- WDMac `logs/`: `dr_a.log`, `dr_b.log`, `dr_c.log`, `dr_look_*.log`, `dr_train_*.log`, `dr_select_*.log`,
  `dr_cand_*.log`, `dr_tune_*.log`, `dr_test_*.log`, `dr_report_*.md`, `dr_extra22_*_val.log`.
- Ranker names: prompt 50 trees × depth 3 = `rkmx_out_d3_n50c`, 50 trees × depth 4 = `rkmx_out_d4_n50c`; sizes
  `d3n20`, `d3n50`, `d4n50`.

## A leave-out price that depends on how displaced the track looks (2026-11-24, 21:29-22:05 CST)

The physicist's go of 2026-11-24: make the leave-out price of the inner top, second or skip (and the inner score threshold of the
top-choice form) depend on how displaced the track looks after the first-stage fit; prompt-looking tracks keep about
100, displaced-looking ones get a low price. Goal: the displaced-track gain of a low price without its prompt z0
cost. The plan, with the success criterion and the deviation classes, was written before any validation width of the
conditional forms and before any test number (`PRICE_CONDITION_PLAN.md` in this folder; frozen copies in
`logs/PRICE_CONDITION_PLAN_as_declared_2026-11-24_2145.md` and `..._with_addendum_2026-11-24_2151.md` on WDMac).
Code: `pricecond.py`, `pcond_diag.py`, `run_pcond_a.sh`, `run_pcond_b.sh`; numbers: `eval/pcond_*` and
`logs/pcond_*` on WDMac. All results are [M] unless marked.

### Answer first

- **Inner top, second or skip, conditional price: the pre-declared criterion is not met, for either ranker.** The prompt z0 part
  works (0.0-0.5 µm against price 16's 9.0 µm), but there is little displaced gain to recover in the reported chain,
  and the condition takes it out of the b/c-hadron daughters:
  - the uniform price 16 itself buys only −30 ± 18 µm (50 trees × depth 4) and −46 ± 19 µm (50 trees × depth 3) of
    displaced d0 on the combined test sample (TTbar alone: −11 ± 20 and −39 ± 23);
  - **b/c-hadron daughters look displaced**: 81-83 % of them have a production radius above 1 mm, and the condition
    flags 12-24 % of them against 1-2 % of prompt tracks. A low price then drops their own IL1 cluster more often
    (1.5-1.9 % → 4.0-6.9 %), and the b/c-daughter d0 core on TTbar test widens by +0.9 ± 0.4 µm (50 trees × depth 4,
    declared pick) and +1.5 ± 0.4 µm (50 trees × depth 3, declared pick), as much as with price 16 (+1.3-1.4 µm).
    The validation files did not show this cost (b/c d0 within ±0.2 µm there).
- **Top choice, conditional inner threshold: met for 50 trees × depth 3, not met for 50 trees × depth 4.**
  - 50 trees × depth 3 (cut 1.5, threshold 0.2): displaced d0 −121 ± 30 µm on the combined test sample at
    +0.1 ± 0.1 µm prompt z0 and no b/c-daughter cost;
  - 50 trees × depth 4 (cut 4, threshold 0.5): −123 ± 30 µm at +0.2-0.3 ± 0.1 µm prompt z0, but that is under half
    of the uniform threshold 0.5's gain (−315 ± 42 µm, at +3.7 µm prompt z0), which the criterion asks for.
  - The top-choice form stays well behind the inner top, second or skip at price 100 either way (combined test, 50 trees × depth 3:
    displaced d0 745 against 554 µm, prompt z0 94.8 against 92.1 µm).
- **Recommended price form: keep the uniform price 100 for the inner top, second or skip.** For a selection that keeps the top
  choice, the conditional inner threshold is a cheap gain worth carrying (tested here with the 50-tree rankers only;
  the lean selection's 20 trees × depth 3 ranker was not run).
- **Hardware cost [E]: about nothing.** 50-70 LUTs per pipeline, no DSP, no extra block RAM (one more word in each
  existing step-1 coefficient set), no added clock.

### What was built

**The condition.** z = |d0₁| / σ₁, with d0₁ the first-stage fit's d0 (OT seed + up to two outer clusters, the
broken-line step 1 of the reported chain) and σ₁ its uncertainty as a table entry:
- the table key is the step-1 coefficient key (|η| bin of 0.1, 4 pT bins, outer-surface pattern, ladder bits of IL3
  and IL4); the entry is the mean model variance over the training tracks with that key (453 keys with at least 20);
- a key with fewer than 20 training tracks takes the model value for the track (1.4-2.0 % of tracks), as the
  coefficient sets do with model-computed entries;
- a track without an outer cluster has d0₁ = the OT d0 and σ₁ = the prior's;
- no truth and no track-MVA output enters. The tabulated σ₁ is within −15 % / +27 % of the per-track model value
  (5-95 %) [training files].

**Why this variable** (training files only, 50 trees × depth 4):

| quantity | flags prompt | flags displaced | flags b/c daughters |
|---|---|---|---|
| \|d0₁\| / σ₁ ≥ 3 | 4.3 % | 53 % | 34 % |
| \|d0₁\| / σ₁ ≥ 5 | 2.2 % | 38 % | 22 % |
| \|d0₁\| / σ₁ ≥ 10 | 0.9 % | 18 % | 10 % |
| OT seed \|d0\| / prior σ ≥ 3 | 2.0 % | 26 % | 10 % |
| first-stage χ² probability below 1 % | 3.3 % | 13 % | 5 % |

- The first-stage χ² adds little: among tracks with z < 5 it flags 8 % of displaced against 2.3 % of prompt.
- Flagged share of displaced tracks by production radius (z ≥ 5): 10 % at 1-5 mm, 30 % at 5-20 mm, 45 % at
  2-5 cm, 50 % beyond 5 cm.
- The b/c-daughter column was in the plan's look but its consequence was not foreseen; see "Why the inner top, second or skip does
  not gain" below.

**The forms.**
- **Form 1, inner top, second or skip:** kept combination = lowest χ² + price × (surfaces left empty), with price = P_lo if z ≥ c,
  else 100. Grid c ∈ {2, 3, 4, 5, 6, 8, 10, 15}, P_lo ∈ {0, 4, 9.21, 16, 30, 50}.
- **Form 2, top choice:** inner score threshold t_hi if z ≥ c, else 0.1 (outer surfaces keep 0.1). Grid: c as above,
  t_hi ∈ {0.2, 0.3, 0.5, 0.7, 0.9, no inner cluster}.

**The chain.** The reported chain: broken-line step 1 and final fit, slots 8 / 4 / 8 / 4, threshold 0.1, high price
100, mixed training. Both rankers on it:
- **50 trees × depth 4** (best resolution), as stored;
- **50 trees × depth 3** (recommended selection): its broken-line step-1 chain was built here for the first time
  (step 1: 367 sets from training tracks + 265 from the model; windows, candidates and step-2 forests from the
  training files only, exactly as for 50 trees × depth 4). Its price-100 line on TTbar test, 21.9 / 91.6 / 499 µm, is
  within errors of the regression-fitted step-1 numbers carried in the final tables (21.8 / 91.8 / 503 µm).

**Consistency checks [M].**
- The recomputed first stage equals the stored one: largest difference 0.0 cm on all 13 role files, both rankers.
- The step-2 choices recomputed from the saved forests equal partb's stored choice files array for array.
- The price-100 and top-choice estimates on the test files equal the stored reported-chain estimates
  (`fu5_est_rkmx_out_d4_n50c_1full.npz`): largest difference 0.0.
- The general chooser with a copy of a candidate appended gives the identical choice (the extra-candidate path).

### Validation (TTbar 8 + H→ττ 4): the picks [M]

Rule (declared): admissible = prompt z0 core and b/c-daughter d0 core each within +1 paired error of the uniform
reference; pick = smallest displaced d0 core. Changes against the uniform reference on the combined validation set,
µm (prompt z0 / b/c-daughter d0 / displaced d0):

| ranker | form | uniform low setting | declared pick | its change | extra line (not pre-declared) | its change |
|---|---|---|---|---|---|---|
| 50 trees × depth 4 | inner top, second or skip price | price 16: +9.0 ± 0.8 / −0.1 ± 0.8 / −67 ± 34 | cut 10, price 4 | +0.0 ± 0.0 / −0.0 ± 0.5 / −8 ± 18 | cut 5, price 9.21 | +0.4 ± 0.2 / −0.2 ± 0.7 / −48 ± 24 |
| 50 trees × depth 4 | top-choice threshold | 0.5: +3.4 ± 0.6 / +0.4 ± 0.8 / −352 ± 65 | cut 4, threshold 0.5 | +0.1 ± 0.1 / −0.0 ± 0.3 / −205 ± 47 | cut 2, threshold 0.5 | +0.5 ± 0.2 / +0.1 ± 0.4 / −269 ± 55 |
| 50 trees × depth 3 | inner top, second or skip price | price 16: +9.5 ± 0.9 / +0.3 ± 0.9 / −47 ± 31 | cut 8, price 4 | +0.1 ± 0.1 / −0.0 ± 0.5 / −11 ± 19 | cut 6, price 4 | +0.4 ± 0.1 / +0.3 ± 0.7 / −34 ± 20 |
| 50 trees × depth 3 | top-choice threshold | 0.2: +0.4 ± 0.3 / +0.0 ± 0.6 / −240 ± 51 | cut 1.5, threshold 0.2 (after the one grid-edge extension) | +0.0 ± 0.2 / −0.1 ± 0.3 / −185 ± 43 | cut 2, threshold 0.3 | +0.5 ± 0.2 / −0.1 ± 0.4 / −274 ± 58 |

- **The declared rule admits only points with a prompt cost of about zero**, because the paired error shrinks with
  the number of tracks the condition touches (0.0-0.2 µm). For the inner top, second or skip that leaves nearly no displaced gain
  on validation (−8 and −11 µm).
- **The extra line** (prompt z0 within +0.5 µm, b/c-daughter d0 within +1 paired error) was declared at 21:51,
  after the 50 trees × depth 4 validation curve and before the 50 trees × depth 3 curve and any test number
  (addendum of the plan). It is reported beside the declared pick, with its label, and judged by the same criterion.
- On validation the conditional price dominates the uniform one: for 50 trees × depth 4, cut 5 with price 9.21 buys
  72 % of price 16's displaced gain at 4 % of its prompt cost; cut 4 with price 9.21 buys more than all of it
  (−75 ± 29 µm) at +1.0 ± 0.2 µm.
- The 50 trees × depth 3 top-choice pick sat at the cut-grid edge (2); the grid was extended once to 1.5, as the plan
  allows, and the pick moved to 1.5 (again the edge; no second extension).
- Full curves: `logs/pcond_tune_<ranker>.log`, `eval/pcond_tune_<ranker>_g.json`.

### Test files, quoted once [M]

Core width ± error (95 % width in brackets), µm. For H→ττ the first column is prompt d0 (25 b/c daughters). Rates
from the kept combination: own cluster kept on IL1, wrong IL1 offers left out, own IL1 top choices dropped, and the
χ² tail share (kept combination's χ² probability below 1 %, matched tracks).

**Inner top, second or skip, 50 trees × depth 4:**

| sample | line | b/c d0 (H→ττ: prompt d0) | prompt z0 | displaced d0 | prompt d0 | own IL1 kept | wrong IL1 left out | own IL1 dropped | χ² tail |
|---|---|---|---|---|---|---|---|---|---|
| TTbar | seedlessRefit | 19.8 ± 0.7 | 89.4 ± 1.1 (1502) | 365 ± 49 | 36.3 | | | | |
| TTbar | price 100 | 21.5 ± 1.0 | 91.0 ± 1.0 (1041) | 468 ± 49 | 37.8 | 0.935 | 34.3 % | 1.0 % | 17.3 % |
| TTbar | price 16 | 22.8 ± 1.2 | 99.9 ± 1.4 (1722) | 457 ± 50 | 40.2 | 0.879 | 56.8 % | 6.8 % | 9.4 % |
| TTbar | **conditional: cut 10, price 4 (declared)** | 22.4 ± 1.0 | 91.0 ± 1.0 (1045) | 466 ± 50 | 37.8 | 0.933 | 39.0 % | 1.2 % | 17.0 % |
| TTbar | conditional: cut 5, price 9.21 (extra line) | 21.8 ± 1.1 | 91.4 ± 1.0 (1090) | 447 ± 50 | 37.9 | 0.932 | 42.7 % | 1.4 % | 16.5 % |
| H→ττ | seedlessRefit | 37.3 ± 0.6 | 92.0 ± 2.4 (1477) | 741 ± 132 | 37.3 | | | | |
| H→ττ | price 100 | 38.3 ± 0.6 | 93.7 ± 2.5 (1019) | 800 ± 236 | 38.3 | 0.935 | 33.5 % | 1.2 % | 16.4 % |
| H→ττ | price 16 | 41.0 ± 0.6 | 102.8 ± 3.0 (1681) | 721 ± 229 | 41.0 | 0.877 | 48.4 % | 7.2 % | 8.6 % |
| H→ττ | **conditional: cut 10, price 4 (declared)** | 38.3 ± 0.6 | 93.7 ± 2.6 (1012) | 764 ± 249 | 38.3 | 0.934 | 36.3 % | 1.2 % | 16.2 % |
| H→ττ | conditional: cut 5, price 9.21 (extra line) | 38.4 ± 0.6 | 93.9 ± 2.5 (1022) | 748 ± 241 | 38.4 | 0.932 | 38.5 % | 1.4 % | 15.8 % |
| combined | seedlessRefit | 19.8 ± 0.8 | 89.8 ± 1.1 (1492) | 418 ± 54 | 36.4 | | | | |
| combined | price 100 | 21.4 ± 1.0 | 91.3 ± 1.2 (1037) | 523 ± 51 | 37.8 | 0.935 | 34.1 % | 1.0 % | 17.1 % |
| combined | price 16 | 22.7 ± 1.1 | 100.3 ± 1.5 (1716) | 493 ± 53 | 40.3 | 0.879 | 55.3 % | 6.9 % | 9.3 % |
| combined | **conditional: cut 10, price 4 (declared)** | 22.2 ± 1.0 | 91.4 ± 1.2 (1039) | 509 ± 52 | 37.8 | 0.934 | 38.5 % | 1.2 % | 16.9 % |
| combined | conditional: cut 5, price 9.21 (extra line) | 21.6 ± 1.1 | 91.9 ± 1.2 (1078) | 489 ± 55 | 38.0 | 0.932 | 42.0 % | 1.4 % | 16.4 % |

**Inner top, second or skip, 50 trees × depth 3:**

| sample | line | b/c d0 (H→ττ: prompt d0) | prompt z0 | displaced d0 | prompt d0 | own IL1 kept | wrong IL1 left out | own IL1 dropped | χ² tail |
|---|---|---|---|---|---|---|---|---|---|
| TTbar | price 100 | 21.9 ± 1.1 | 91.6 ± 1.1 (1217) | 499 ± 54 | 38.1 | 0.932 | 36.1 % | 1.0 % | 17.4 % |
| TTbar | price 16 | 23.2 ± 1.1 | 100.8 ± 1.5 (1832) | 459 ± 53 | 40.6 | 0.876 | 59.8 % | 6.8 % | 9.5 % |
| TTbar | **conditional: cut 8, price 4 (declared)** | 23.4 ± 1.1 | 91.7 ± 1.1 (1226) | 481 ± 54 | 38.1 | 0.930 | 43.5 % | 1.2 % | 17.0 % |
| TTbar | conditional: cut 6, price 4 (extra line) | 23.6 ± 1.2 | 91.8 ± 1.1 (1251) | 462 ± 52 | 38.1 | 0.928 | 45.9 % | 1.4 % | 16.7 % |
| H→ττ | price 100 | 38.6 ± 0.5 | 95.1 ± 2.6 (1243) | 855 ± 225 | 38.6 | 0.931 | 35.4 % | 1.3 % | 16.7 % |
| H→ττ | price 16 | 41.2 ± 0.7 | 103.6 ± 3.2 (1893) | 775 ± 191 | 41.2 | 0.874 | 52.6 % | 7.2 % | 8.8 % |
| H→ττ | **conditional: cut 8, price 4 (declared)** | 38.6 ± 0.5 | 95.0 ± 2.7 (1243) | 839 ± 229 | 38.6 | 0.930 | 38.8 % | 1.4 % | 16.4 % |
| H→ττ | conditional: cut 6, price 4 (extra line) | 38.6 ± 0.5 | 95.4 ± 2.7 (1253) | 839 ± 228 | 38.6 | 0.929 | 41.6 % | 1.5 % | 16.2 % |
| combined | price 100 | 21.9 ± 1.0 | 92.1 ± 1.2 (1194) | 554 ± 54 | 38.2 | 0.932 | 35.9 % | 1.1 % | 17.3 % |
| combined | price 16 | 23.0 ± 1.1 | 101.2 ± 1.5 (1845) | 508 ± 54 | 40.7 | 0.876 | 58.5 % | 6.9 % | 9.4 % |
| combined | **conditional: cut 8, price 4 (declared)** | 23.2 ± 1.1 | 92.3 ± 1.2 (1211) | 542 ± 54 | 38.2 | 0.930 | 42.7 % | 1.3 % | 16.9 % |
| combined | conditional: cut 6, price 4 (extra line) | 23.5 ± 1.2 | 92.4 ± 1.2 (1243) | 528 ± 55 | 38.3 | 0.928 | 45.1 % | 1.4 % | 16.6 % |

(seedlessRefit as in the first table.)

**Changes on the same tracks, with the paired error** (prompt z0 / b/c-daughter d0, for H→ττ prompt d0 /
displaced d0), µm:

| ranker | line | TTbar against price 100 | H→ττ against price 100 | combined against price 100 | combined against price 16 |
|---|---|---|---|---|---|
| 50 trees × depth 4 | price 16 | +9.0 ± 0.6 / +1.4 ± 0.6 / −11 ± 20 | +9.1 ± 1.3 / +2.6 ± 0.4 / −79 ± 62 | +9.0 ± 0.6 / +1.3 ± 0.6 / −30 ± 18 | — |
| 50 trees × depth 4 | **cut 10, price 4 (declared)** | +0.0 ± 0.0 / **+0.9 ± 0.4** / −2 ± 10 | +0.0 ± 0.1 / +0.0 ± 0.0 / −37 ± 31 | +0.1 ± 0.0 / +0.8 ± 0.4 / −14 ± 10 | −8.9 ± 0.6 / −0.5 ± 0.6 / +16 ± 17 |
| 50 trees × depth 4 | cut 5, price 9.21 (extra line) | +0.4 ± 0.1 / +0.3 ± 0.4 / −22 ± 16 | +0.2 ± 0.3 / +0.1 ± 0.1 / −52 ± 41 | +0.5 ± 0.1 / +0.3 ± 0.3 / −34 ± 19 | −8.4 ± 0.6 / −1.1 ± 0.5 / −4 ± 17 |
| 50 trees × depth 3 | price 16 | +9.2 ± 0.7 / +1.3 ± 0.6 / −39 ± 23 | +8.6 ± 1.3 / +2.6 ± 0.4 / −80 ± 76 | +9.0 ± 0.6 / +1.1 ± 0.6 / −46 ± 19 | — |
| 50 trees × depth 3 | **cut 8, price 4 (declared)** | +0.1 ± 0.1 / **+1.5 ± 0.4** / −17 ± 13 | −0.0 ± 0.1 / +0.0 ± 0.0 / −16 ± 31 | +0.1 ± 0.1 / +1.4 ± 0.5 / −13 ± 13 | −8.9 ± 0.6 / +0.2 ± 0.6 / +34 ± 18 |
| 50 trees × depth 3 | cut 6, price 4 (extra line) | +0.2 ± 0.1 / **+1.7 ± 0.6** / −36 ± 17 | +0.3 ± 0.2 / +0.0 ± 0.0 / −16 ± 37 | +0.3 ± 0.1 / +1.6 ± 0.5 / −26 ± 16 | −8.8 ± 0.6 / +0.5 ± 0.7 / +20 ± 17 |

**Top choice with the conditional inner threshold** (change against the top choice at 0.1, same tracks; prompt z0 /
b/c-daughter d0 (H→ττ: prompt d0) / displaced d0):

| ranker | line | TTbar: displaced d0 | TTbar change | H→ττ change | combined: prompt z0 / displaced d0 | combined change | χ² tail (combined) |
|---|---|---|---|---|---|---|---|
| 50 trees × depth 4 | top choice, 0.1 | 756 ± 77 | — | — | 93.2 (1310) / 803 ± 72 | — | 20.8 % |
| 50 trees × depth 4 | uniform 0.5 | 442 ± 55 | +4.4 ± 0.5 / −0.2 ± 0.5 / −314 ± 46 | +2.9 ± 0.8 / +1.4 ± 0.3 / −395 ± 136 | 96.9 (1225) / 488 ± 52 | +3.7 ± 0.4 / −0.5 ± 0.5 / −315 ± 42 | 17.7 % |
| 50 trees × depth 4 | **cut 4, threshold 0.5 (declared)** | 627 ± 73 | +0.2 ± 0.1 / −0.1 ± 0.4 / −129 ± 33 | +0.2 ± 0.3 / +0.0 ± 0.1 / −142 ± 87 | 93.5 (1348) / 680 ± 64 | +0.3 ± 0.1 / −0.2 ± 0.3 / −123 ± 30 | 20.0 % |
| 50 trees × depth 4 | cut 2, threshold 0.5 (extra line) | 551 ± 69 | +0.6 ± 0.2 / −0.1 ± 0.4 / −205 ± 40 | +0.6 ± 0.4 / +0.3 ± 0.1 / −261 ± 120 | 93.8 (1398) / 617 ± 61 | +0.7 ± 0.2 / −0.1 ± 0.4 / −186 ± 36 | 19.3 % |
| 50 trees × depth 3 | top choice, 0.1 | 800 ± 72 | — | — | 94.7 (1675) / 866 ± 72 | — | 21.7 % |
| 50 trees × depth 3 | uniform 0.2 | 633 ± 72 | +0.6 ± 0.2 / −0.1 ± 0.3 / −167 ± 36 | +0.4 ± 0.5 / +0.3 ± 0.2 / −134 ± 105 | 95.3 (1408) / 704 ± 65 | +0.6 ± 0.2 / +0.1 ± 0.3 / −162 ± 33 | 20.2 % |
| 50 trees × depth 3 | **cut 1.5, threshold 0.2 (declared)** | 678 ± 71 | +0.1 ± 0.1 / −0.0 ± 0.2 / −121 ± 32 | +0.1 ± 0.3 / +0.1 ± 0.1 / −98 ± 98 | 94.8 (1638) / 745 ± 65 | +0.1 ± 0.1 / +0.2 ± 0.2 / −121 ± 30 | 20.8 % |
| 50 trees × depth 3 | uniform 0.3 | 541 ± 65 | +1.7 ± 0.3 / −0.1 ± 0.4 / −258 ± 38 | +0.8 ± 0.7 / +0.6 ± 0.2 / −336 ± 125 | 96.3 (1361) / 614 ± 58 | +1.6 ± 0.3 / +0.1 ± 0.4 / −252 ± 37 | 19.3 % |
| 50 trees × depth 3 | cut 2, threshold 0.3 (extra line) | 634 ± 69 | +0.2 ± 0.1 / −0.1 ± 0.3 / −165 ± 29 | +0.4 ± 0.3 / +0.2 ± 0.1 / −220 ± 122 | 95.0 (1700) / 705 ± 61 | +0.3 ± 0.1 / −0.3 ± 0.2 / −161 ± 33 | 20.6 % |

Rates of the top-choice lines (TTbar; own IL1 kept / wrong IL1 offers left out / own IL1 top choices dropped):
top choice 0.941 / 0 / 0 (50 trees × depth 4) and 0.937 / 0 / 0 (50 trees × depth 3); declared conditional
0.939 / 19.7 % / 0.2 % and 0.935 / 18.3 % / 0.2 %; extra line 0.936 / 30.5 % / 0.6 % and 0.934 / 25.1 % / 0.4 %;
uniform 0.5: 0.908 / 61.2 % / 3.5 %; uniform 0.2: 0.928 / 30.7 % / 1.0 %. Full tables:
`logs/pcond_report_<ranker>.md`, `logs/pcond_test_<ranker>.log`, `eval/pcond_test_<ranker>_g.json`.

**Tracks flagged on the test files** (TTbar; prompt / b/c daughters / displaced):

| ranker | cut | prompt | b/c daughters | displaced |
|---|---|---|---|---|
| 50 trees × depth 4 | 10 (declared price) | 0.9 % | 11.8 % | 18.6 % |
| 50 trees × depth 4 | 5 (extra line price) | 2.3 % | 23.9 % | 36.7 % |
| 50 trees × depth 4 | 4 (declared threshold) | 3.0 % | 29.4 % | 43.8 % |
| 50 trees × depth 3 | 8 (declared price) | 1.4 % | 15.5 % | 23.8 % |
| 50 trees × depth 3 | 6 (extra line price) | 2.1 % | 20.8 % | 31.7 % |
| 50 trees × depth 3 | 1.5 (declared threshold) | 15.3 % | 54.1 % | 69.8 % |

H→ττ flags the same shares of prompt and displaced tracks within 1.5 points, and fewer b/c daughters (8-40 % of 25
tracks).

### Verdicts against the pre-declared criterion

Criterion: (1) prompt protected — TTbar prompt z0 within +2 paired errors and +1.0 µm, TTbar b/c-daughter d0
within +2 paired errors, H→ττ prompt z0 within +2 paired errors; (2) displaced gain — combined displaced d0 better
than the uniform reference by more than 2 paired errors, and at least half of the uniform low setting's gain.

| ranker | line | prompt protected | displaced gain | verdict |
|---|---|---|---|---|
| 50 trees × depth 4 | inner top, second or skip, cut 10, price 4 (declared) | no: b/c d0 +0.95 ± 0.38 | no: −14 ± 10; price 16 −30 | **not met** |
| 50 trees × depth 3 | inner top, second or skip, cut 8, price 4 (declared) | no: b/c d0 +1.50 ± 0.43 | no: −13 ± 13; price 16 −46 | **not met** |
| 50 trees × depth 4 | inner top, second or skip, cut 5, price 9.21 (extra line) | no: prompt z0 +0.42 ± 0.14 (above 2 errors, below 1.0 µm) | no: −34 ± 19 (1.8 errors; more than price 16's −30) | not met |
| 50 trees × depth 3 | inner top, second or skip, cut 6, price 4 (extra line) | no: b/c d0 +1.68 ± 0.56 | no: −26 ± 16 | not met |
| 50 trees × depth 4 | top choice, cut 4, threshold 0.5 (declared) | yes: +0.17 ± 0.11; b/c −0.1 | no: −123 ± 30 is significant but under half of the uniform 0.5's −315 | **not met** |
| 50 trees × depth 3 | top choice, cut 1.5, threshold 0.2 (declared) | yes: +0.06 ± 0.12; b/c −0.0 | yes: −121 ± 30; uniform 0.2 −162 | **met** |
| 50 trees × depth 4 | top choice, cut 2, threshold 0.5 (extra line) | no: prompt z0 +0.62 ± 0.20 | yes: −186 ± 36; uniform −315 | not met |
| 50 trees × depth 3 | top choice, cut 2, threshold 0.3 (extra line) | yes: +0.21 ± 0.14 | yes: −161 ± 33; uniform 0.3 −252 | met |

**Overall, as declared: the inner top, second or skip form (the headline) is not met; the top-choice form is partly met (one
ranker of two).** Per-line verdicts: `eval/pcond_verdict_<ranker>_g.json`.

### Why the inner top, second or skip does not gain: b/c daughters look displaced [M, diagnostic after the test quote]

No choice was made from this diagnostic (`pcond_diag.py`, `eval/pcond_diag_g.json`). Own IL1 top choices dropped,
by class:

| ranker | set | line | b/c daughters | displaced | prompt | b/c-daughter d0 core |
|---|---|---|---|---|---|---|
| 50 trees × depth 4 | validation | price 100 / 16 / cut 10, price 4 / cut 5, price 9.21 | 0.8 / 5.3 / 2.9 / 2.9 % | 1.0 / 6.4 / 3.7 / 4.2 % | 0.9 / 6.7 / 1.0 / 1.2 % | 23.4 / 23.4 / 23.4 / 23.2 µm |
| 50 trees × depth 4 | test | the same | 1.5 / 7.9 / 4.7 / 4.0 % | 1.7 / 8.0 / 4.6 / 4.6 % | 1.0 / 6.8 / 1.0 / 1.2 % | 21.4 / 22.7 / 22.2 / 21.6 µm |
| 50 trees × depth 3 | validation | price 100 / 16 / cut 8, price 4 / cut 6, price 4 | 1.0 / 5.0 / 3.6 / 5.2 % | 1.3 / 7.1 / 5.1 / 6.8 % | 1.0 / 6.8 / 1.1 / 1.2 % | 24.0 / 24.3 / 23.9 / 24.2 µm |
| 50 trees × depth 3 | test | the same | 1.9 / 7.9 / 5.5 / 6.9 % | 1.9 / 8.1 / 5.3 / 6.9 % | 1.0 / 6.8 / 1.1 / 1.2 % | 21.9 / 23.0 / 23.2 / 23.5 µm |

(Combined samples; b/c-daughter d0 core over TTbar and H→ττ together.)

- **The condition does what it was built for on prompt tracks:** their own-cluster losses stay at 1.0-1.2 %
  against 6.7-6.8 % with price 16, hence the 0.0-0.5 µm prompt cost.
- **It cannot tell a b/c daughter from a far-displaced track.** 81-83 % of b/c daughters are in the "displaced"
  class themselves (production radius above 1 mm), and their |d0| / σ₁ is large by nature. For a b/c daughter the
  inner clusters are usually right and carry its d0; for a track produced beyond IL1 or IL2 the inner offers are
  wrong. A low price treats both the same, so the b/c daughters lose own IL1 clusters about as often as with a uniform
  price 16 (4-7 % against 8 %).
- **The validation files were blind to the b/c cost** (735 b/c daughters, core moved by −0.2 to +0.2 µm), the test
  files were not (1,454 b/c daughters, +0.3 to +1.7 µm, monotonic in the share of b/c daughters losing their
  cluster). The declared admissibility on validation passed lines whose b/c cost showed up only on test.
- **The displaced gain of a low price is small in this chain anyway:** the inner top, second or skip at price 100 already leaves out
  34-36 % of wrong IL1 offers on the fixed ladder-bit tables. Price 16 adds −11 ± 20 µm (50 trees × depth 4) and
  −39 ± 23 µm (50 trees × depth 3) on the TTbar test, −30 and −46 µm on the combined sample. The older, pre-mixed
  chain quoted in the task gave −21 µm (473 → 452, 50 trees × depth 4) and −56 µm (548 → 492, 20 trees × depth 3).
- **The top-choice form gains because it has no leave-out at all:** the conditional threshold is its only way to
  leave a wrong inner offer out, so each flagged track gains much more there, and a b/c daughter keeps its
  high-scoring own cluster (a raised score threshold drops only low-scoring clusters, which are seldom the own one).

### Hardware cost [E]

Per pipeline, on top of the stages in "Final resource tables":

| item | form | LUTs | DSPs | block RAM | clocks |
|---|---|---|---|---|---|
| c × σ₁ as one more 16-bit word in each step-1 coefficient set (about 630 sets: 10 kbit) | both | 0 | 0 | 0 (inside the stage-7 coefficient RAM; at worst 1 block RAM of 18 kb if the word width is full) | 0 (read with the coefficients) |
| \|d0₁\| ≥ c × σ₁: one 16-18-bit magnitude comparison after the step-1 fit | both | 10-20 | 0 | 0 | 0-1, in parallel with the step-2 projection |
| the 1-bit flag carried to the final choice (stages 8-9: 47-55 clocks at 360 MHz) | Form 1 | 2-3 (shift-register LUTs) | 0 | 0 | 0 |
| two price constants instead of one into the cost adders of the 5 combinations with an empty surface | Form 1 | 30-40 | 0 | 0 | 0 (constant select folded into the adder input) |
| the 1-bit flag carried to the inner ranking output (stages 8-9: 47-55 clocks) | Form 2 | 2-3 (shift-register LUTs) | 0 | 0 | 0 |
| a second score threshold on each of the 4 inner surfaces' top choice, selected by the flag | Form 2 | 30-40 | 0 | 0 | 0 |
| **total** | Form 1 / Form 2 | **about 45-65 / 45-65** | **0** | **0** | **0** |

Per unit (2 pipelines) about 90-130 LUTs: 0.004 % of a VP1802 and 0.008 % of a VU13P. A table of prices over
several bins of z (instead of one cut) adds one comparison and one constant per bin; still under 200 LUTs.

### The extra-candidate design (built, not trained or evaluated)

- `choose_general` in `pricecond.py` makes the final choice an argmin over a list of candidates. Each candidate
  carries its fit, its χ², its number of surfaces left empty, an optional cost offset and an optional
  "exists for this track" mask; the price may be a number or one value per track (the condition).
- The nine combinations of inner top, second or skip are the first nine entries. A second inner ranker's top choice (for example one
  trained on displaced tracks) would be a tenth entry: its own fit, its χ² and its empty-surface count; the price,
  the condition and the nine others stay as they are. A check with a copy of a candidate appended gives the
  identical choice.
- **Its cost if built [E]:**
  - its fit is one more combination (about 10 multiplications per inner surface with a cluster, at most 40) plus
    its χ² (about 50-250);
  - the argmin goes from 9 to 10 inputs, still 4 levels;
  - the second ranker itself (24 more forests per pipeline) dominates: about 196k LUTs at 50 trees × depth 3;
  - latency about unchanged, since the second ranker runs beside the first.
- The physicist has not decided on that ranker. The diagnostic above adds a reason to consider it: a ranker sees
  the clusters themselves and can keep a b/c daughter's own cluster while leaving a far-displaced track's wrong one
  out; a price on z cannot.

### Choices for the physicist (each with the alternative)

1. **Inner top, second or skip: keep price 100 (recommended), or take a conditional price despite the b/c cost.**
   - The best measured trade is the extra line for 50 trees × depth 4 (cut 5, price 9.21): all of price 16's
     displaced gain (−34 ± 19 against −30 ± 18 µm, combined test) for +0.4-0.5 µm prompt z0 instead of +9.0 µm, and
     +0.3 ± 0.4 µm b/c-daughter d0 instead of +1.4 ± 0.6.
   - It fails the declared criterion (prompt z0 above 2 paired errors; displaced gain 1.8 paired errors), and it was
     chosen after the validation curve was seen.
   - For 50 trees × depth 3 every conditional line costs +1.5-1.7 µm of b/c-daughter d0.
2. **Top-choice form: carry the conditional inner threshold**, or leave it. It meets the criterion for 50 trees ×
   depth 3 (−121 µm displaced, +0.1 µm prompt z0, about 50 LUTs). It matters only for a selection that keeps the top
   choice: the lean selection, whose 20 trees × depth 3 ranker was not run here (about 15 minutes of jobs to add).
3. **A displacement condition that spares b/c daughters (not tested).** For example, flag only above an absolute
   |d0₁| of several millimetres (beyond the b/c range), or add an upper cut on the step-1 χ². Any such form would need
   files not yet looked at for its test, since TTbar 9, 10 and H→ττ 5 have now shown the b/c effect. H→ττ 7 and 8
   are still clean.
4. **The extra candidate** (a displaced-trained second inner ranker): the code path exists. The diagnostic argues for
   it over any price form, at about 196k LUTs per pipeline [E].
5. **The declared admissibility rule** (prompt z0 within +1 paired error) is too strict for a conditional form: the
   paired error falls with the number of tracks touched. A fixed µm bound (like the extra line's 0.5 µm), or a ratio
   of gain to cost, would suit this kind of form better. This is a lesson for the next pre-declaration, not a reason
   to change this verdict.

### Deviations from the plan

- **Minor, as declared:** the one grid-edge extension (50 trees × depth 3, top choice: cut 1.5 added on
  validation); the extra line of the addendum (reported beside, not replacing, the declared pick); extra report
  lines (flagged shares, the diagnostic after the quote).
- **Not in the plan, minor:** the 50 trees × depth 3 broken-line step-1 chain had to be built (step 1, windows,
  candidates, step-2 forests) because it existed only with the regression-fitted step 1. It was built from training
  files only, the same code as for 50 trees × depth 4, and its step-2 forests were trained once (in the validation
  run) and then reused for every set.
- **Material: none.** No test file entered a choice; the variable, forms, grids, rule and criterion are as written
  before the test; no truth and no track-MVA output in the condition.

### Resources [M]

- Every job through `run_guarded.py` (1.4 GB kill, 12 GB disk floor, one guarded job at a time), and `pricecond.py`
  refuses to start while a live process holds the heavy-lane lock (the lock file held a finished job of
  2026-11-23, process gone).
- 3 threads (xgboost `nthread` 3, `OMP_NUM_THREADS=3`).
- 33 guarded jobs, none killed; two `report` runs stopped on a name-parsing error and were rerun after the fix;
  the diagnostic was rerun once after an unused line was removed (identical output).
  Peaks:
  - first stage 1.07-1.14 GB (31-32 s);
  - the nine combinations of inner top, second or skip 1.00-1.11 GB (112-138 s);
  - tuning 1.08-1.10 GB (32-35 s);
  - the 50 trees × depth 3 chain 0.31-1.04 GB;
  - everything else below 0.6 GB.
- Internal disk free 23.4 GB throughout. Outputs on WDMac 167 MB (`eval/pcond_*`) + 197 MB (the 50 trees × depth 3
  broken-line chain). Nothing deleted.

### Files

- Plan: `doc-archive/br-gbl/PRICE_CONDITION_PLAN.md`, with frozen copies `logs/PRICE_CONDITION_PLAN_as_declared_2026-11-24_2145.md` and
  `logs/PRICE_CONDITION_PLAN_with_addendum_2026-11-24_2151.md` on WDMac.
- Code (`scratch_local/direct_regression_bdt/`): `pricecond.py`, `pcond_diag.py`, `run_pcond_a.sh`, `run_pcond_b.sh`.
- WDMac `eval/`:
  - first stage: `pcond_s1_<ranker>_g_<sample>_fNN.npz`, `pcond_s1_<ranker>_g.json`; training-file look:
    `pcond_explore_rkmx_out_d4_n50c_g.json`;
  - choices: `pcond_choice_<ranker>_g_slots8-4-8-4_<set>.npz` and their `_check.json`; combinations:
    `pcond_combos_<ranker>_g_{val,test}.npz`;
  - tuning: `pcond_tune_<ranker>_g.json` (50 trees × depth 3 before the edge extension: `_grid1.json`);
  - test: `pcond_test_<ranker>_g.json`; verdicts `pcond_verdict_<ranker>_g.json`; diagnostic `pcond_diag_g.json`;
  - the new 50 trees × depth 3 broken-line chain: `step1_rkmx_out_d3_n50c_g_*`, `partb_pairs_`, `partb_windows_`,
    `partb_step1_`, `partb_choice_..._val`, `partb_results_..._val` with `rkmx_out_d3_n50c_g`; `tables/cand2_rkmx_out_d3_n50c_g_*`;
    `models/step2_rkmx_out_d3_n50c_g_slots8-4-8-4_*.ubj`.
- WDMac `logs/`: `pcond_a.log`, `pcond_b.log`, `pcond_tune_<ranker>.log`, `pcond_test_<ranker>.log`, `pcond_report_<ranker>.md`.
- Ranker names: 50 trees × depth 4 = `rkmx_out_d4_n50c`; 50 trees × depth 3 = `rkmx_out_d3_n50c`.

## Board budget and time slices (written 2026-11-22 17:19-18:10 CST; items 1-5; input bit widths not done)

Mixed-training chain throughout (training TTbar 1, 2, 3, 5, 7 + H→ττ 1, 2, 3; validation TTbar 8 + H→ττ 4; test
TTbar 9, 10 + H→ττ 5; H→ττ 7, 8 and TTbar 4, 6 never read). Score threshold 0.1, ejection price 100, frozen.
Labels: [M] measured, [E] estimated. Code: `slices.py`, `partb.py --s1 gbl`, `fu5.py`. Logs on WDMac under
`/Volumes/WDMac/smartpixels_scratch/direct_regression_bdt/logs/` (`slices_queue.log`, `gbl_step1_chain.log`,
`gbl_step1_chain2.log`, `fu5_chain.log`, `fu5_seqcheck.log`).

### Section summary

- **Step 1 until now used the regression-fitted (two-pass) coefficients**, and the narrowed windows were derived
  from that fit. Only the final fit used the broken-line ladder-bit tables.
- **Step 1 as the broken-line fit (fixed tables, OT seed, up to 2 outer clusters) is now built. It does not narrow
  the windows; on the discs it is slightly worse** [M]. Step-1 resolution is the same (prompt z0 559 against 556 µm).
- **Fewer inner slots:** with 4 / 4 / 4 / 4 the own cluster is in the IL1 slots for 94.3 % of crossings instead of
  95.8 %, and IL1 top-1 falls from 0.946 to 0.935 (50 trees × depth 4). On the headline table that costs 1.1-1.3 µm of prompt z0
  and nothing else.
- **The final fit over all clusters from the OT seed and a second update on top of step 1 are the same thing:**
  largest difference 3 × 10⁻⁷ µm on 3,000 tracks [M, per-track matrices].
- **Time slices [M]:** a phi sector receives 20.8 OT tracks per TTbar event on average (99 %: 42; largest seen 62;
  per link 10.4, 99 %: 25, largest 42), 19.3 for H→ττ. The links' capacity is 104 tracks each. At this occupancy
  **2 shared pipelines serve 6 time slices with no queue to speak of and 9 slices with a 99.9 % wait of 28 clocks;
  3 shared pipelines serve 9 slices with a 99.9 % wait of 4 clocks** (slices evenly spaced in time).
- **TTbar at 200 pileup is not the worst case.** The shared design is sized for the average; at 5 times the TTbar
  occupancy (still half the links' capacity) 4 pipelines for 4 slices drop 0.6 % of tracks at a 50-clock limit and
  for 9 slices more than half.

### Item 1. Step 1 as the broken-line fit

**What it was.** Step 1 (ranker's top choice on IL3, IL4, ID3, ID4, then a fit) used the regression-fitted two-pass
coefficients of Part B, and the narrowed windows of every result so far were sized from that fit's projection.

**What it is now (option `--s1 gbl`).** OT track as the seed with the fitted prior A + B/pT² per |η| bin; up to two
outer clusters; one fixed table per (|η| bin of 0.1, pT bin, which outer surfaces, ladder bits); one pass.
367 sets from training tracks plus 263 computed from the model (50 trees × depth 4 chain) [M].

**"The broken-line fit with a 2-cluster update first", in plain sentences.**
1. The seed is the OT track's five parameters; its uncertainty is a table entry (per |η| bin, as A + B/pT²), not
   the track's own covariance.
2. Each of the two outer clusters gives two residuals against the OT-only projection (r·Δφ, and Δz or Δr): four
   numbers x.
3. The update is p₁ = p_OT + K₁ x, with K₁ a fixed 5 × 4 table entry: **20 multiplications (10 with one cluster)**
   and an adder tree; the regression-fitted two-pass step it replaces took 52 (26).
4. The covariance of p₁ is another table entry of the same bin; nothing about it is computed per track.
5. The projection to an inner surface is the OT-only projection plus a fixed 2 × 5 matrix times (p₁ − p_OT), which
   is a fixed 2 × 4 table times the same x: 8 multiplications per inner surface, or about 40 as costed before.
6. The window half-widths on the inner surface come from the same bin and the number of outer clusters used.

**Final fit: over all clusters from the OT seed, or a second update on top of step 1?** They are the same estimate.
Checked with per-track matrices on the true clusters of 3,000 test tracks: largest difference in d0 or z0
3.2 × 10⁻⁷ µm, largest relative difference 6 × 10⁻⁸ [M]. In hardware the one fit from the OT seed is the simpler:
the residuals against the OT-only projection exist anyway, and one table per surface pattern gives all five
parameters as a sum of per-surface terms. A second update would need tables that also take the outer residuals
(the inner residuals against the step-1 projection are correlated with them), and it would save nothing.

**Own-cluster residuals against the step-1 projection, before and after** [M, training files; µm]:

| ranker | surface | step-1 class | regression-fitted step 1: r-φ core / z or r core / r-φ 98 % / z or r 98 % | broken-line step 1 |
|---|---|---|---|---|
| 50 trees × depth 4 | IL1 | 1 | 163 / 486 / 1264 / 8534 | 175 / 496 / 1452 / 12574 |
| 50 trees × depth 4 | IL1 | 2 | 71 / 156 / 472 / 2074 | 73 / 158 / 494 / 2224 |
| 50 trees × depth 4 | IL2 | 1 | 92 / 278 / 793 / 4920 | 98 / 276 / 829 / 5124 |
| 50 trees × depth 4 | IL2 | 2 | 31 / 57 / 173 / 524 | 31 / 58 / 186 / 568 |
| 50 trees × depth 4 | ID1 | 1 | 81 / 118 / 824 / 2564 | 88 / 118 / 1095 / 3791 |
| 50 trees × depth 4 | ID1 | 2 | 49 / 77 / 686 / 1529 | 64 / 86 / 700 / 1734 |
| 50 trees × depth 4 | ID2 | 1 | 57 / 80 / 935 / 3076 | 64 / 83 / 1343 / 4529 |
| 50 trees × depth 4 | ID2 | 2 | 28 / 55 / 476 / 961 | 43 / 63 / 480 / 1190 |
| 20 trees × depth 3 | IL1 | 2 | 73 / 159 / 742 / 3873 | 75 / 161 / 745 / 4036 |
| 20 trees × depth 3 | IL2 | 2 | 32 / 58 / 254 / 793 | 32 / 59 / 270 / 887 |
| 20 trees × depth 3 | ID1 | 2 | 51 / 80 / 1106 / 2085 | 67 / 88 / 1130 / 2242 |
| 20 trees × depth 3 | ID2 | 2 | 29 / 56 / 862 / 1479 | 44 / 64 / 828 / 1601 |

- **The broken-line step 1 does not narrow the windows.** In the barrel it is equal within a few percent; on the
  discs the cores are 10-55 % wider. Reading: the ladder bit exists only for the barrel; on a disc the lever arm
  varies continuously inside an |η| bin, and the two-pass radius term of the regression-fitted step handled that.
- Step-1 parameters, prompt tracks, core widths (50 trees × depth 4) [M]: d0 189 µm, z0 559 µm, φ0 2.33 mrad, tan λ 5.36 × 10⁻³
  with the broken-line step; 184, 556, 2.33, 5.41 with the regression-fitted one.

**Fewer inner slots** (broken-line step 1; TTbar test; own cluster in the step-2 slots / top-ranked is own) [M]:

| ranker | inner slots IL1 / IL2 / ID1 / ID2 | IL1 | IL2 | ID1 top-1 | ID2 top-1 |
|---|---|---|---|---|---|
| 50 trees × depth 4 | 8 / 4 / 8 / 4 | 0.958 / 0.946 | 0.965 / 0.959 | 0.959 | 0.955 |
| 50 trees × depth 4 | 4 / 4 / 4 / 4 | 0.943 / 0.935 | 0.965 / 0.959 | 0.957 | 0.955 |
| 50 trees × depth 4 | 4 / 2 / 4 / 2 | 0.943 / 0.935 | 0.954 / 0.950 | 0.957 | 0.954 |
| 20 trees × depth 3 | 8 / 4 / 8 / 4 | 0.956 / 0.935 | 0.966 / 0.950 | | |
| 20 trees × depth 3 | 4 / 4 / 4 / 4 | 0.938 / 0.925 | 0.966 / 0.950 | | |
| 20 trees × depth 3 | 4 / 2 / 4 / 2 | 0.938 / 0.925 | 0.953 / 0.944 | | |

- Halving the IL1 slots costs 1.5-1.8 points of own clusters in the slots and 1.0-1.1 points of IL1 top-1; halving
  the IL2 slots a further 1.1-1.3 points on IL2. The discs lose 0.0-0.2.

**Headline table for the inner slot counts** [M]. Ranker 50 trees × depth 4 in both steps; final fit on ladder-bit tables;
core width ± error (95 % width), µm; change against the reported chain (regression-fitted step 1, inner slots
8 / 4 / 8 / 4) with the paired error. The 20 trees × depth 3 ranker follows below.

| step 1, inner slots | choice | TTbar: b/c d0 | prompt z0 | displaced d0 | change: b/c d0 / prompt z0 / displaced d0 | H→ττ: prompt z0 | displaced d0 | change: prompt z0 / displaced d0 |
|---|---|---|---|---|---|---|---|---|
| seedlessRefit | | 19.8 ± 0.7 (673) | 89.4 ± 1.1 (1502) | 365 ± 49 | | 92.0 ± 2.4 (1477) | 741 ± 132 | |
| regression-fitted, 8 / 4 / 8 / 4 (reported chain) | top choice | 22.6 ± 1.4 (670) | 92.2 ± 1.0 (1295) | 744 ± 76 | — | 96.1 ± 2.6 (1319) | 1494 ± 253 | — |
| | inner top, second or skip, price 100 | 21.5 ± 1.1 (656) | 91.0 ± 1.0 (1050) | 466 ± 48 | — | 94.3 ± 2.6 (1043) | 948 ± 239 | — |
| broken-line, 8 / 4 / 8 / 4 | top choice | 22.8 ± 1.3 (604) | 92.8 ± 1.1 (1335) | 756 ± 77 | +0.2 ± 0.4 / +0.6 ± 0.4 / +12 ± 36 | 94.8 ± 2.5 (1126) | 1151 ± 234 | −1.2 ± 0.7 / −343 ± 133 |
| | inner top, second or skip, price 100 | 21.5 ± 1.0 (633) | 91.0 ± 1.0 (1041) | 468 ± 49 | 0.0 ± 0.2 / −0.1 ± 0.2 / +2 ± 15 | 93.7 ± 2.5 (1019) | 800 ± 236 | −0.6 ± 0.6 / −148 ± 83 |
| broken-line, 4 / 4 / 4 / 4 | top choice | 22.6 ± 1.4 (639) | 93.9 ± 1.1 (1471) | 709 ± 72 | +0.1 ± 0.4 / +1.7 ± 0.4 / −35 ± 35 | 96.8 ± 2.5 (1333) | 1075 ± 218 | +0.8 ± 0.8 / −418 ± 142 |
| | inner top, second or skip, price 100 | 21.6 ± 1.1 (629) | 92.3 ± 1.1 (1092) | 476 ± 54 | +0.1 ± 0.3 / +1.3 ± 0.3 / +10 ± 16 | 95.5 ± 2.4 (1068) | 741 ± 226 | +1.2 ± 0.7 / −207 ± 109 |
| broken-line, 4 / 2 / 4 / 2 | top choice | 22.9 ± 1.4 (654) | 94.8 ± 1.1 (1593) | 703 ± 66 | +0.4 ± 0.4 / +2.6 ± 0.4 / −41 ± 35 | 97.6 ± 2.7 (1510) | 1142 ± 244 | +1.6 ± 0.9 / −352 ± 141 |
| | inner top, second or skip, price 100 | 21.6 ± 1.1 (674) | 93.0 ± 1.1 (1163) | 484 ± 55 | +0.1 ± 0.3 / +2.0 ± 0.3 / +18 ± 19 | 95.5 ± 2.5 (1105) | 741 ± 234 | +1.2 ± 0.8 / −207 ± 107 |

**The same for the 20 trees × depth 3 ranker** [M], inner top, second or skip at price 100:

| step 1, inner slots | TTbar: b/c d0 | prompt z0 | displaced d0 | change against the first line: b/c d0 / prompt z0 / displaced d0 | H→ττ: prompt z0 | displaced d0 |
|---|---|---|---|---|---|---|
| step 1 regression-fitted, inner slots 8/4/8/4 | 22.7 ± 1.2 (736) | 94.3 ± 1.2 (1912) | 561 ± 63 | — | 96.6 ± 2.5 | 1005 ± 244 |
| step 1 broken-line, inner slots 8/4/8/4 | 22.3 ± 1.1 (722) | 94.5 ± 1.2 (1812) | 542 ± 56 | -0.4 ± 0.3 / +0.2 ± 0.3 / -18 ± 22 | 96.6 ± 2.5 | 892 ± 224 |
| step 1 broken-line, inner slots 4/4/4/4 | 22.4 ± 1.2 (794) | 95.4 ± 1.2 (1917) | 549 ± 59 | -0.3 ± 0.3 / +1.1 ± 0.3 / -12 ± 26 | 98.2 ± 2.7 | 914 ± 225 |
| step 1 broken-line, inner slots 4/2/4/2 | 22.5 ± 1.2 (806) | 95.7 ± 1.2 (1961) | 557 ± 63 | -0.2 ± 0.3 / +1.4 ± 0.3 / -4 ± 28 | 98.6 ± 2.7 | 926 ± 230 |

- **With the same slots, the broken-line step 1 gives the same headline table as the regression-fitted one** (every
  TTbar change within one paired error at price 100), although its disc windows are a little wider. On H→ττ it is
  equal in prompt z0 and better for displaced tracks (−148 ± 83 µm at price 100, −343 ± 133 µm with the top choice).
- **Inner slots can go below 8 / 4 / 8 / 4 at a small, measured cost in prompt z0:** 4 / 4 / 4 / 4 costs
  1.3 ± 0.3 µm (TTbar, price 100) and 4 / 2 / 4 / 2 costs 2.0 ± 0.3 µm; b/c-daughter d0 and displaced d0 do not
  move. The scoring forests of step 2 go from 24 to 16 or 12 per pipeline (of 48 in all).


**The disc group-bit test (one test, as asked)** [M]. Two bits per disc for the cluster's z sub-plane (each disc
has exactly four), in the step-1 and final broken-line tables; ranker 50 trees × depth 4; inner slots 8 / 4 / 8 / 4.

| own-cluster residual cores, two outer clusters (r-φ / r, µm) | ID1 | ID2 | IL1 | IL2 |
|---|---|---|---|---|
| regression-fitted step 1 | 49 / 77 | 28 / 55 | 71 / 156 | 31 / 57 |
| broken-line step 1 | 64 / 86 | 43 / 63 | 73 / 158 | 31 / 58 |
| broken-line step 1 with disc z bits | 56 / 81 | 35 / 58 | 72 / 157 | 31 / 58 |

| TTbar test, inner top, second or skip, price 100 | b/c d0 | prompt z0 | displaced d0 | change against the reported chain: b/c d0 / prompt z0 / displaced d0 |
|---|---|---|---|---|
| regression-fitted step 1 (reported chain) | 21.5 ± 1.1 | 91.0 ± 1.0 (1050) | 466 ± 48 | — |
| broken-line step 1 | 21.5 ± 1.0 | 91.0 ± 1.0 (1041) | 468 ± 49 | 0.0 ± 0.2 / −0.1 ± 0.2 / +2 ± 15 |
| broken-line step 1 and final tables with disc z bits | 21.5 ± 1.1 | 92.5 ± 1.1 (1153) | 473 ± 54 | +0.1 ± 0.5 / **+1.5 ± 0.5** / +7 ± 21 |

- **Verdict by the stated criterion: not met; left as it is.** The disc bits recover about half of the difference in
  the disc cores (ID1 64 → 56 against 49; ID2 43 → 35 against 28), not all of it, and the headline gets worse in
  prompt z0 by 1.5 ± 0.5 µm on TTbar (H→ττ +1.9 ± 1.3 µm). Likely cause: 256 times more table keys on the discs
  thin the training tracks per set (510 sets from training tracks and 677 from the model in step 1 alone).
- **The reported chain kept the regression-fitted step 1 at this point; superseded 2026-11-24: the physicist chose
  the plain broken-line step 1 (no disc bits).** The plain broken-line step 1 gives an
  equal headline table and is the one to take if one fit everywhere is wanted; its only measured cost is the wider
  disc window. Continuous disc radius as a table input, or a radius term as in the two-pass fit, was not tried.

### Item 3. The ranker, optimised for size

Mixed chain, the same forest size in both steps, outer slots 8 / 4 / 8 / 4 and inner 8 / 4 / 8 / 4 (48 forests per
pipeline), regression-fitted step 1, ladder-bit final fit [M: nodes, rates, widths; E: LUTs]. High-cost: 12 LUTs per
trained split node; low-cost: 1.5 per node plus 20 per tree. Widths: TTbar test, inner top, second or skip at price 100; the
change of prompt z0 against the 50 trees × depth 4 ranker carries its paired error.

| ranker | LUTs per pipeline, high / low cost | share of a full tree | IL1 top-1 | b/c d0 | prompt z0 | change against 50 trees × depth 4 | displaced d0 | prompt d0 | top choice only: prompt z0 (change) | H→ττ prompt z0, inner top, second or skip (change) |
|---|---|---|---|---|---|---|---|---|---|---|
| 10 trees of depth 3 | 40k / 15k | 0.99 | 0.921 | 23.4 | 97.4 | +6.4 ± 0.6 | 670 | 39.8 | 105.7 (+13.5 ± 0.9) | 99.7 (+5.4 ± 1.1) |
| 20 trees × depth 3 | 80k / 29k | 0.99 | 0.934 | 22.7 | 94.3 | +3.2 ± 0.4 | 561 | 38.9 | 98.3 (+6.1 ± 0.6) | 96.6 (+2.3 ± 0.9) |
| 35 trees × depth 3 | 138k / 51k | 0.97 | 0.940 | 22.3 | 92.8 | +1.8 ± 0.4 | 523 | 38.4 | 95.9 (+3.7 ± 0.5) | 96.8 (+2.5 ± 0.8) |
| 20 trees × depth 4 | 164k / 40k | 0.94 | 0.941 | 22.3 | 92.2 | +1.2 ± 0.4 | 551 | 38.2 | 95.7 (+3.5 ± 0.5) | 94.8 (+0.5 ± 0.8) |
| **50 trees × depth 3** | **193k / 72k** | 0.95 | 0.943 | 21.8 | 91.8 | **+0.7 ± 0.3** | 503 | 38.0 | 94.1 (+1.9 ± 0.4) | 94.7 (+0.4 ± 0.7) |
| 35 trees × depth 4 | 269k / 67k | 0.88 | 0.945 | 21.4 | 91.3 | +0.3 ± 0.2 | 489 | 38.0 | 93.5 (+1.3 ± 0.4) | 94.5 (+0.2 ± 0.6) |
| 50 trees × depth 4 | 367k / 94k | 0.84 | 0.946 | 21.5 | 91.0 | — | 466 | 37.7 | 92.2 | 94.3 |

- **The knee is at about 140-190k LUTs per pipeline** (35 trees × depth 3 to 50 trees × depth 3, or 20 trees × depth 4). Below it,
  halving the forest costs 3 µm (20 trees × depth 3) and then 6 µm (10 trees × depth 3) of prompt z0; above it, doubling
  buys under 1 µm.
- **The smallest ranker within 1 µm of the 50 trees × depth 4 prompt numbers (inner top, second or skip, price 100) is 50 trees × depth 3:**
  prompt z0 +0.7 ± 0.3 µm, prompt d0 +0.3 µm, at 193k LUTs per pipeline (386k per processor with two pipelines,
  22 % of a VU13P) against 367k (733k, 42 %). In the low-cost case 35 trees × depth 4 is the cheaper of the two (67k
  against 72k) and closer (+0.3 µm).
- **With the top choice only, no smaller ranker is within 1 µm** (35 trees × depth 4: +1.3 ± 0.4; 50 trees × depth 3:
  +1.9 ± 0.4): inner top, second or skip covers part of what a smaller forest misses.
- **Sparsity:** these small forests are nearly full trees (84-99 %); there is little to gain from pruning. The
  thresholds per input and their sharing were not counted for the rankers.
- **Slots:** inner 4 / 4 / 4 / 4 instead of 8 / 4 / 8 / 4 removes 8 of the 48 forests (17 % of the LUTs) for
  1.1-1.3 µm of prompt z0 (item 1).
- **Not done: input bit widths** (12, 10, 8 bits). The forests were trained and run on floating-point inputs.

### Item 4. Time slices per board

**Tracks per phi sector and per link, per event** [M] (every `L1TTrack`; `L1TTrack_phiSector`; the two links of a
sector taken as η < 0 and η ≥ 0, my assumption; TTbar files 1, 2, 3, 5, 7, 8, 9, 10 = 800 events; H→ττ files 1-5
= 250 events):

| | mean | median | 90 % | 99 % | 99.9 % | largest |
|---|---|---|---|---|---|---|
| TTbar, per sector | 20.8 | 20 | 29 | 42 | 52 | 62 |
| TTbar, per link | 10.4 | | 16 | 25 | 33 | 42 |
| H→ττ, per sector | 19.3 | 19 | 27 | 37 | 44 | 50 |
| H→ττ, per link | 9.6 | | 15 | 21 | 28 | 32 |

No link exceeds 78 tracks (the 128-bit format's capacity), let alone 104, in these samples. The mean link carries
a tenth of its capacity.

**Design (a): each slice has its own two pipelines.** No queue; resources and links scale with k. Item 5 will cost
it.

**Design (b): P shared pipelines fed by a merger of the k slices' links** [M on emulated arrivals]. **Not applicable
under the physicist's ruling of 2026-11-24** (no truncation; every slice processes up to 104 tracks per link, so each
slice has its own two pipelines); kept as a recorded study.
Model: 240 MHz, 108 clocks per 450 ns period; each slice delivers one event per period on 2 links, one track per
clock per link from the start of its packet; a board's k slices are independent events drawn from the measured
(event, sector) counts; one first-in first-out queue; P tracks leave per clock; a track that would wait more than
W clocks is dropped. 5,000 periods per setting. "Spread": the k slices are evenly spaced in time; "adjacent": k
consecutive bunch crossings (6 clocks apart).

TTbar occupancy, slices evenly spaced; wait in clocks (mean / 99 % / 99.9 % / largest) and share dropped at
W = 20, 50, 100:

| k slices | P = 2 | dropped (20 / 50 / 100) | P = 3 | dropped | P = 4 | dropped |
|---|---|---|---|---|---|---|
| 1 | 0 / 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 / 0 | 0 | 0 / 0 / 0 / 0 | 0 |
| 2 | 0 / 0 / 0 / 0 | 0 | 0 / 0 / 0 / 0 | 0 | 0 / 0 / 0 / 0 | 0 |
| 3 | 0.00 / 0 / 0 / 3 | 0 | 0 / 0 / 0 / 0 | 0 | 0 / 0 / 0 / 0 | 0 |
| 4 | 0.01 / 0 / 3 / 5 | 0 | 0 / 0 / 0 / 0 | 0 | 0 / 0 / 0 / 0 | 0 |
| 6 | 0.18 / 3 / 6 / 13 | 0 | 0.00 / 0 / 1 / 3 | 0 | 0 / 0 / 0 / 0 | 0 |
| 9 | 2.81 / 18 / 28 / 39 | 7.5 × 10⁻⁴ / 0 / 0 | 0.08 / 2 / 4 / 7 | 0 | 0.00 / 0 / 0 / 2 | 0 |

Utilisation (mean tracks per clock over P): k = 9 with P = 2 is 0.87; with P = 3, 0.58; with P = 4, 0.43.
H→ττ is a little lighter: k = 9, P = 2 gives 1.09 / 10 / 15 / 22 and 1 × 10⁻⁵ dropped at W = 20.

Adjacent slices (bursts), TTbar:

| k | P = 2 | dropped (20 / 50 / 100) | P = 3 | dropped | P = 4 | dropped |
|---|---|---|---|---|---|---|
| 3 | 4.1 / 15 / 20 / 26 | 3 × 10⁻⁴ / 0 / 0 | 0.9 / 5 / 8 / 10 | 0 | 0.1 / 1 / 2 / 5 | 0 |
| 4 | 6.4 / 22 / 28 / 38 | 5.9 × 10⁻³ / 0 / 0 | 1.5 / 8 / 12 / 16 | 0 | 0.2 / 2 / 4 / 8 | 0 |
| 9 | 18.2 / 52 / 63 / 77 | 0.157 / 3.3 × 10⁻³ / 0 | 4.2 / 18 / 23 / 36 | 1 × 10⁻³ / 0 / 0 | 0.5 / 5 / 8 / 12 | 0 |

- **At the measured occupancy the shared design is cheap:** 2 pipelines for up to 6 evenly spaced slices, 3 for 9,
  with waits of a few clocks at the 99.9 % point. If a board's slices are adjacent in time, one more pipeline buys
  the same.
- **TTbar at 200 pileup is not the worst case.** The links can deliver 104 tracks each per event, 10 times the
  mean seen here. With every link full, k slices deliver 2k tracks per clock for 104 of 108 clocks, and nothing
  short of P = 2k pipelines keeps up: design (b) then equals design (a). Occupancy scaled up (TTbar × factor, capped
  at 104 per link), evenly spaced slices, limit W = 50 clocks [M on emulated arrivals]:

  | occupancy | k = 3, P = 2 | k = 3, P = 4 | k = 4, P = 2 | k = 4, P = 4 | k = 9, P = 2 | k = 9, P = 4 |
  |---|---|---|---|---|---|---|
  | × 2 (42 per sector): mean wait / dropped | 0.4 / 0 | 0 / 0 | 2.1 / 0 | 0 / 0 | 50 / 42 % | 2.0 / 0 |
  | × 3 (62 per sector) | 7.4 / 0.14 % | 0 / 0 | 44 / 14 % | 0.1 / 0 | 50 / 62 % | 50 / 23 % |
  | × 5 (104 per sector) | 49 / 30 % | 0.5 / 0 | 50 / 47 % | 15 / 0.6 % | 50 / 77 % | 50 / 54 % |

- **What sets the worst case in practice.** The 104 tracks per link are a format limit (156 link words per packet at
  96 bits per track), not an occupancy. **Question for the physicist: at what number of tracks per phi sector (or per
  link) does the track finder itself truncate?** That number, not 104, is the worst case design (b) must be sized for.
- **What sharing does and does not share.** Shared track pipelines also share the grid store's read ports and the
  ranker and fit logic. The cluster side does NOT share: every slice's event needs its own cluster input links and
  its own cluster store, so those scale with k in both designs.
- So (b) is a bet on occupancy: sized for TTbar it truncates in events 3-5 times denser, which are still within what
  the track finder can send. How dense the densest physics events are per sector (jets in one sector, heavy
  flavour, high pileup tails) is not measured here: 800 TTbar events show at most 62 tracks in a sector, 3 times
  the mean.

### Item 2. What the broken-line fit can hand to the track MVAs (desk work; nothing trained)

Source for the common list: `track-mvas-unattached-clusters/standard_retrain.md` (81 inputs with both angles: the
track-level inputs, per surface a crossed flag, an attached flag and the signed χ² in x, y, α, β, the χ² totals, the
running sum of ln(Sv/σ²), and the five final variances). k = surfaces with a cluster (mean 3.7), n = 2k.

**The claim about the covariance, made concrete.**
- A fit over N added clusters has a covariance of dimension 5 + 2N (parameters plus two kinks per cluster). True.
- **In a linear fit the covariance does not depend on the measured values at all**, only on geometry, material,
  momentum and the measurement errors. This holds for the Kalman refit too: its final variances vary from track to
  track only through which surfaces contributed, pT, η, the radii, and its cluster-size-dependent errors.
- **With fixed tables the covariance is a table entry of the bin** (|η| 0.1, pT bin, surface pattern, ladder bits).
  It carries exactly the information of the bin index, which the track MVAs already have (η, pT, the attached
  flags). Handing it over is free and adds nothing a tree could not get from the bin.
- A per-track solve (about 8,000 multiplications) would add only the continuous radius and pT dependence inside a
  bin. It adds nothing measurement-dependent. Not worth it for the MVAs.

**What IS per track in the fixed-table form** [E for the multiplications]:

| quantity | per track? | multiplications | note |
|---|---|---|---|
| residual of each chosen cluster after the fit, per coordinate | yes | 10 per surface (a fixed 2 × 5 matrix times the correction), 37 at the mean | sign included |
| its χ² term: residual² / σ² with σ from the table | yes | 2 per coordinate, 4 per surface | signed form: sign × that |
| total χ² of the fit (the quadratic form) | yes | n² + n (63 at the mean) | already computed when more than one combination is fitted |
| fitted kink (scattering angle) at each surface, two components | yes | one more fixed table: 2 n per kink component, about 8 k² (110 at the mean) for all | its expected width is a table entry, so a pull costs one more multiplication each |
| the chosen cluster's score, and the margin to the second-best | yes | 0 (one subtraction) | per surface |
| number of clusters in the window, per surface | yes | 0 | already a ranker input |
| why a surface is empty: not crossed / no cluster in the window / top score below threshold / ejected by the fit | yes | 0 | a 2-bit code per surface |
| which combination was kept (top or second on each inner layer), χ² gap to the runner-up combination | yes | 0 | only with more than one combination |
| step-1 class (outer clusters used) and step-1 χ² | yes | 0 / already computed | |
| how far the fit moved the track: δpᵀ M δp with M a table entry | yes | 25 + 5 | the analogue of the refit's "shift χ²" |
| covariance, final variances, information gained | **no** (bin entry) | 0 | see above |

**Mapping: common-list input → rank-then-fit equivalent.**

| common-list input | equivalent here | exact, analogue, or none |
|---|---|---|
| OT track inputs (parameters, χ² terms, stub count, hit pattern, quality) | the same OT track inputs | exact |
| refitted parameters, where the list uses them | the fit's five parameters | exact in meaning |
| crossed flag per surface | crossing by the OT-only (outer) or step-1 (inner) projection | analogue: geometric crossing, not the refit's visit record |
| attached flag per surface | a cluster is in the kept combination; plus the empty-reason code | exact in meaning, with more detail |
| signed χ² in x, y per surface | sign × (residual after the fit)² / σ² per coordinate | **analogue, not the same quantity**: the refit's are increments at the moment of the sequential visit; these are residuals of the final fit. Closest free substitute for the increment: the cluster's difference against the projection it was selected in (a ranker input already) |
| signed χ² in α, β per surface | (cluster angle − fitted direction)² / σ², signed: 2-3 multiplications per surface | analogue: a consistency check, since the fit does not use the angles |
| χ² totals (x, y, α, β) | sums of the per-surface terms (free), and the fit's own χ² | analogue for the sums; the fit's χ² has no counterpart in the list |
| five final variances | the bin's table entry | **no per-track equivalent**: same information as η, pT and the attached flags |
| running sum of ln(Sv/σ²) | the bin's table entry (information gained) | **no per-track equivalent**, for the same reason |
| (not in the list) | scores and margins, window counts, empty-reason codes, kept-combination index, kinks, shift χ² | new inputs with no counterpart in the list |

- **No equivalent:** the five final variances and the running sum, as per-track quantities. The refit's versions
  carry per-track information mainly through the surface pattern (which the flags give) and through its
  cluster-size-dependent errors (not available here by ruling).
- **Different in kind:** every per-surface χ² (final-fit residual against sequential increment).
- **Cost of the full per-track set** (residuals, χ² terms, total χ², kinks, shift χ²): about 37 + 15 + 63 + 110 + 30
  = about 255 multiplications per pipeline at the mean, about 1,050 at 8 surfaces; without the kinks 145 and 530.
- Whether the track MVAs lose or gain with these inputs is not known; they were not trained on them here.

### Item 5. Budget per time slice and per board (desk arithmetic; first version)

Single-FPGA board. Sources: [F1] `HARDWARE_ESTIMATE.md` (VU13P: 1,728,000 LUTs, 12,288 DSPs, 1,280 UltraRAM blocks,
2,688 block RAMs, 128 transceivers; looked up there from AMD DS890); [F2] `CLUSTER_PREPROCESSING.md` (grid store,
preprocessing lanes, latency chain); [M] this study; [E] arithmetic here. **The Versal Premium VP1802 numbers are
NOT looked up:** the vendor selection guide (XMP463) and DS950 downloaded but their tables could not be read as text
here. The VP1802 column below is **from memory and unverified** (about 3.36M LUTs, 14,352 DSP engines, 68 GTYP
lanes at up to 32.75 Gb/s, GTM lanes "140 (70)" = 140 at 58 Gb/s or 70 at 112 Gb/s, two 58 Gb/s lanes combining
into one 112 Gb/s lane); its UltraRAM count I do not remember. It must be confirmed before any use.

**Per time slice** (one event per 450 ns; its own 2 track links; 2 track pipelines in design (a)):

| item | LUTs | DSPs | memory | transceivers | clocks | label |
|---|---|---|---|---|---|---|
| cluster input, 12,000 clusters of 32 bits per event | | | | 39 at 25 Gb/s class (312 clusters per link per period); 31 at 32.75; 18 at 58; 9 at 112 | | E from the physicist's sizing |
| cluster input, 16,000 clusters | | | | 52 / 41 / 23 / 12 | | E |
| track input | | | | 2 | 3-6 | F1 |
| track output, 256 bits per track | | | | 4 | 2-4 | given |
| cluster buffer for 4 µs as a plain list (about 9-10 events × 12,000 or 16,000 × 32 bits) | | | 3.8 / 5.1 Mb | | | E |
| the same as the grid store a track can address | | | 480-770 UltraRAM blocks (138-222 Mb) | | fetch 3-4, twice | F2 |
| preprocessing lanes | 60-220k | 300-1,900 | 240-1,250 block RAMs | | 12-25, before the track arrives | F2 |
| rankers, both steps, 48 forests per pipeline, 2 pipelines: 20 trees × depth 3 | 159k (58k low-cost) | 0 | | | 14-16 + 13-16 | M nodes, E LUTs |
| the same, 50 trees × depth 4 | 710k (185k low-cost) | 0 | | | same | M, E |
| fits, top choice: step 1 (20) + projection update (40) + final one-pass fit (80 at 8 surfaces), 2 pipelines | small | 280 | 7,139 coefficient sets, under 28 Mb | | 10-12 + 5-6 + 10-12 | E |
| fits, inner top or second (final fit and 4 χ²: 348 at 8 surfaces) | small | 816 | same | | +10-13 | E |
| fits, inner top, second or skip (1,110 at 8 surfaces) | small | 2,340 | same | | +12-15 | E |
| seven track MVAs as trees (about 6,400 comparators), 2 pipelines | 154k at 12 LUTs per comparator | 0 | | | 13-16 | E |
| seven track MVAs as a network, 1,500 / 3,000 / 6,000 multiplications per track, 2 pipelines | not estimated | 3,000 / 6,000 / 12,000 | | | not estimated (placeholder sizes) | E |

**With the sorted-list store each of the two fetches is 2 clocks longer: add 4 clocks to the chains below.**

**Latency chain with the one-pass fit** [E]: the chain of [F2] is 105-126 clocks (top choice) and 118-141 (9 fits),
carrying about 20 clocks for each of two fits. A one-pass fit is 10-12 clocks [F1], so each chain is 16-20 clocks
shorter: **about 87-108 clocks (top choice) and 100-123 (9 fits)**. With the track MVAs as trees (13-16 clocks):
**100-124 clocks, 0.42-0.52 µs (top choice); 113-139 clocks, 0.47-0.58 µs (9 fits).** Inside 1 µs with a factor 2 of
margin. A network's latency is not estimated.

**Per-slice totals, design (a)** [E]:

| configuration | LUTs | DSPs | UltraRAM blocks | transceivers at 25 Gb/s (12,000 / 16,000 clusters) |
|---|---|---|---|---|
| ranker 20 trees × depth 3, top-choice fit, MVAs as trees | 0.37-0.53M | 0.6-2.2k | 480-770 | 45 / 58 |
| ranker 50 trees × depth 4, inner top, second or skip fits, MVAs as trees | 0.92-1.08M | 2.6-4.2k | 480-770 | 45 / 58 |
| ranker 50 trees × depth 4, inner top, second or skip fits, MVAs as a 3,000-multiplication network | 0.77-0.93M + the network's LUTs | 8.6-10.2k | 480-770 | 45 / 58 |

**How many time slices fit one device, by each resource** [E]:

| resource | VU13P | VP1802 (unverified numbers) |
|---|---|---|
| transceivers, 12,000 / 16,000 clusters, all links at 25 Gb/s class | **2 / 2** (128 / 45, 128 / 58) | not applicable as such |
| transceivers at 32.75 Gb/s | 3 / 2 (128 / 37, 128 / 47) | tracks and clusters on 68 GTYP: 1 / 1 |
| transceivers with clusters on 58 Gb/s lanes (18 / 23 per slice) and tracks on GTYP | none on this device | 7 / 6 |
| transceivers with clusters on 112 Gb/s lanes (9 / 12 per slice) | none | 7 / 5 |
| UltraRAM, **sorted-list store, about 70 blocks per slice (assumed form)** | about 18 (1,280 blocks) | unknown |
| UltraRAM, simple grid store, 480-770 blocks per slice (comparison) | 1-2 | unknown |
| LUTs, ranker 20 trees × depth 3 with MVAs as trees (to 70 % of the device) | 2-3 | 4-6 |
| LUTs, ranker 50 trees × depth 4 with MVAs as trees | **1** | 2 |
| DSPs, top-choice fit, MVAs as trees | 5-20 | 6-23 |
| DSPs, inner top, second or skip fits, MVAs as trees | 2-4 | 3-5 |
| DSPs, inner top, second or skip fits, MVAs as a 3,000-multiplication network | **1** | 1 |

**The slices-per-board count three ways** (track pipelines only; the cluster side scales with k in every design):

| design | pipelines for k = 3 | k = 4 | k = 6 | k = 9 | what it rests on |
|---|---|---|---|---|---|
| (a) own pipelines per slice | 6 | 8 | 12 | 18 | link capacity (104 tracks per link); no queue |
| (b) at TTbar occupancy, with one spare pipeline | 3 | 3 | 3 | 4 | M: 2 pipelines suffice up to k = 6 and 3 for k = 9 (99.9 % wait 4-6 clocks) |
| (b) sized for 2 × TTbar occupancy | 3 | 4 | 5 | 7 | E from the utilisation staying below about 0.6; M at k = 3, 4, 9 for P = 2, 4 |
| (b) sized for 3 × TTbar occupancy | 4 | 5 | 7 | 10 | E the same way; M: k = 4, P = 4 has no loss; k = 9, P = 4 drops 23 % |

- **What binds first on a VU13P: the cluster input links, not the trees and, with the sorted-list store, not the
  memory.** Transceivers allow 2 slices (3 at 32.75 Gb/s with 12,000 clusters). The store is assumed in its
  sorted-list form (about 70 UltraRAM blocks per slice, 4 clocks more per track; see the store table below); in its
  simple grid form it would allow 1-2 slices. Sharing track pipelines (design (b)) does not help the links, because
  each slice's event needs its own cluster links.
- LUTs bind next: 1 slice with the 50 trees × depth 4 ranker, 2-3 with the 20 trees × depth 3 one, in the high-cost case. In design (b)
  at TTbar occupancy the ranker, fit and MVA logic of 3-4 pipelines serves up to 9 slices, so LUTs would then allow
  as many slices as the cluster-side LUTs (60-220k per slice) leave room for: about 5-15.
- DSPs bind only if the track MVAs become a network of 3,000 multiplications or more per track, or with 9 fits at
  full width in design (a).
- **To reach 3-4 slices on one device:** cluster links of 58 Gb/s or faster (or half the clusters, or half the bits
  per cluster); the sorted-list store; design (b) with 3-4 shared pipelines. LUTs then decide: with shared pipelines
  the 50 trees × depth 3 ranker (item 3) costs 193k LUTs per pipeline, so 3-4 pipelines are 0.6-0.8M LUTs before the
  track MVAs and the cluster-side lanes (60-220k per slice); on a VU13P that is at the 70 % mark for 3 slices. **To reach 9:** on top of that, cluster input at 112 Gb/s is
  still 81-108 lanes, more than the 70 I recall for the VP1802, so the cluster count per event has to fall by about
  a factor 2; the sorted-list store (about 630 blocks for 9 slices) fits.
**Why the grid store is 100 times the raw content, and leaner organisations** [E; desk item, from the numbers of
`CLUSTER_PREPROCESSING.md` section 2 (e)].

Where the factor between 4-5 Mb (10 events × 12,000-16,000 clusters × 32 bits) and 480-770 UltraRAM blocks
(138-222 Mb) comes from:

| factor | value | why |
|---|---|---|
| word width | 72 bits instead of 32 | the store holds the preprocessed cluster (global position, radius offset, direction, ladder bit), and an UltraRAM word is 72 bits |
| fixed capacity per cell | about 7 | cells × K slots: 111,000 words per event for about 9,300 clusters per sector; the mean cell holds 0.2-1.0 clusters but K is 8 (IL1, discs) or 4 (IL2-IL4) so that under 0.2 % are lost |
| events in flight | 7-9 | clusters wait about 4 µs for their tracks |
| copies | 2 | one per track pipeline, because two readers and the writer are 3 accesses on 2 ports |
| whole blocks | 1.0-1.5 | each of the 4 × K memories of a surface is at least one block |
| **product** | 8.0 Mb per event × 9 × 2 = 144 Mb, 768 blocks after rounding | against 0.37-0.51 Mb per event raw |

Leaner organisations (per time slice; the full grid is 480-770 blocks, 1-2 slices per VU13P):

| organisation | UltraRAM blocks per slice | slices per VU13P by memory | what it costs |
|---|---|---|---|
| **clusters as one list sorted by cell + a start-and-count table per cell** (the compact alternative of the preprocessing document) | about 70 (1.1 Mb per event × 9 × 2) | about 18 | a sort by cell at ingest (108-216 clocks, before the tracks arrive, inside the 4 µs wait); 2 more clocks in each of the two fetches (+4 clocks per track); the list must sit in K interleaved memories so that K consecutive entries are read in one clock; no cluster lost to a cell's capacity |
| **smaller capacity where occupancy is low**: K = 2 on IL3, IL4, K = 4 on the discs, 8 on IL1, 4 on IL2 | about 280-450 (65,000 instead of 111,000 words per event) | 2-4 | clusters lost to full cells: 2.0-3.2 % on IL3, IL4 and 2.2-3.7 % on the discs (averages; more inside jets), instead of under 0.2 % |
| **one copy instead of one per pipeline** (two half-size memories written and read in alternation, or design (b) where the shared pipelines read one event at a time) | 240-385 | 3-5 | no latency; the write and the two reads have to be scheduled on two ports; not worked out |
| **fewer events in flight** (clusters held upstream and sent to arrive with their tracks: 4-5 events instead of 9) | 270-430 | 3-4 | needs the cluster source to delay; outside this board |
| the second and third together | about 140-225 | 5-9 | the losses of the second |

- "Storing only the cells a sector's tracks can reach" is already in the estimate: the cells are counted per 40°
  sector with a ± 0.05 rad margin. It gives nothing further.
- Storing the raw 32-bit clusters and preprocessing them after the fetch would halve the width but puts 3-12 clocks
  and 2,700-5,400 DSPs on the track path (preprocessing document); not a gain.
- **So the store binds only in its simplest form.** The sorted list with a per-cell pointer brings it to about 70
  blocks per slice for 4 clocks of latency, after which the transceivers (2-3 slices at 25-33 Gb/s) and then the
  LUTs are what limit a VU13P. I would carry "about 70-450 blocks, depending on the organisation" in the budget
  instead of 480-770.

- Every number in this item is an estimate built on the physicist's cluster sizing and on unverified VP1802
  figures; the cluster-side rows carry the answer and are the least certain.

### Revision of 2026-11-24: the physicist's rulings applied

Rulings and facts (the physicist, 2026-11-24): **(1)** no truncation of tracks; 104 tracks per link IS the limit and
all must be processed. **(2)** The Versal board carries a VP1802 with **120 links (30 QSFP modules), each usable at
25 Gb/s (NRZ, compatible with the VU13P) or at 56 or 112 Gb/s (PAM4)** [looked up by the physicist; it replaces my
unverified transceiver figures]. **(3)** Step 1 is the plain broken-line fit. **(4)** Clusters stay in their raw
32-bit form until shortly before the tracks arrive. Everything below is estimated [E] unless marked.
**The VP1802's LUT, DSP and memory figures remain from memory and unverified** (about 3.36M LUTs, 14,352 DSPs;
UltraRAM not known to me): I still cannot read the vendor table here.

**1. Own pipelines per slice is the baseline.** Every time slice has its own two track pipelines, each taking one
track per clock for a full link. The shared-pipeline tables of item 4 stay as a recorded study and are **not
applicable under this ruling**; the rows "design (b)" of the pipelines table likewise.

**Track links per slice.** A 25 Gb/s-class link carries 156 words of 64 bits per 450 ns period, i.e. 39 output
tracks of 256 bits; at 56 and 112 Gb/s, 87 and 175 (scaled by the line rate).

| input format | tracks per slice | input links (25 Gb/s) | output links at 25 Gb/s | at 56 Gb/s | at 112 Gb/s |
|---|---|---|---|---|---|
| 96 bits, 104 per link | 208 | 2 | **6** (5.3; 4 links carry only 156) | 3 | 2 |
| 128 bits, 78 per link | 156 | 2 | 4 | 2 | 1 |

**2. Time slices per device by resource, VP1802 board with 120 links.**

Links per slice (cluster links at 312 clusters of 32 bits per 25 Gb/s link per period, 699 at 56 Gb/s, 1,398 at
112 Gb/s; the 2 track inputs stay at 25 Gb/s and each occupies one link; outputs at the same rate as the clusters):

| line rate of cluster and output links | 12,000 clusters: cluster + track in + out = links per slice (96-bit / 128-bit input) | slices by links | 16,000 clusters: links per slice | slices by links |
|---|---|---|---|---|
| 25 Gb/s | 39 + 2 + 6 = 47 / 39 + 2 + 4 = 45 | **2** / 2 | 52 + 2 + 6 = 60 / 58 | **2** / 2 |
| 56 Gb/s | 18 + 2 + 3 = 23 / 22 | **5** / 5 | 23 + 2 + 3 = 28 / 27 | **4** / 4 |
| 112 Gb/s | 9 + 2 + 2 = 13 / 12 | **9** / 10 | 12 + 2 + 2 = 16 / 15 | **7** / 8 |

LUTs per slice, own pipelines (2 per slice): scoring forests of both steps from the ranker scan [M nodes]; the
seven track MVAs as trees 154k (6,400 comparators at 12 LUTs, two pipelines) in the high-cost case and about 40k in
the low-cost case (rough); cluster-side lanes 60-220k; fits small. Slices to 70 % of 3.36M LUTs (unverified):

| ranker (trees × depth) | forests per slice, high / low cost | per-slice total with MVAs as trees, high cost | slices by LUTs | low cost | slices by LUTs | high cost with the MVAs as a network (no MVA trees) | slices |
|---|---|---|---|---|---|---|---|
| 20 trees × depth 3 | 160k / 58k | 0.37-0.53M | 4-6 | 0.16-0.32M | 7-14 | 0.22-0.38M | 6-10 |
| 50 trees × depth 3 | 386k / 144k | 0.60-0.76M | 3 | 0.24-0.40M | 5-9 | 0.45-0.61M | 3-5 |
| 50 trees × depth 4 | 733k / 188k | 0.95-1.11M | 2 | 0.29-0.45M | 5-8 | 0.79-0.95M | 2 |

DSPs per slice (two pipelines, sized for the largest surface pattern): fits 280 (top choice), 816 (inner top or second),
2,340 (inner top, second or skip); cluster preprocessing 300-1,900; track MVAs as a network 3,000 / 6,000 / 12,000 for 1,500 /
3,000 / 6,000 multiplications per track. Slices by 14,352 DSPs (unverified):

| track MVAs | top-choice fit | inner top or second | inner top, second or skip |
|---|---|---|---|
| as trees (no DSPs) | 6-24 | 5-12 | 3-5 |
| network, 1,500 multiplications per track | 2-4 | 2-3 | 1-2 |
| network, 3,000 | 1-2 | 1-2 | 1 |
| network, 6,000 | 1 | 1 | **0** (one slice needs 14,600-16,200) |

Memory: about 95-150 UltraRAM blocks per slice with the raw buffer and the sorted-list store (ruling 4, below). The
VP1802's UltraRAM count is unknown to me, so no slice count by memory is given for it; on a VU13P it would be 8-13.

**What binds at each line rate, and the slice count** (VP1802 board; 96-bit track input; 12,000 / 16,000 clusters):

| line rate | by links | binding resource and resulting slices: trees for the track MVAs, high-cost LUTs | low-cost LUTs | track MVAs as a network of 3,000 multiplications |
|---|---|---|---|---|
| 25 Gb/s | 2 / 2 | **links: 2** (with the 50 trees × depth 4 ranker LUTs also give 2) | links: 2 | **DSPs: 1-2** |
| 56 Gb/s | 5 / 4 | **LUTs: 2 (50 trees × depth 4), 3 (50 trees × depth 3), 4-5 (20 trees × depth 3)**; with 20 trees × depth 3 the links bind at 16,000 clusters | links: 5 / 4 | DSPs: 1-2 |
| 112 Gb/s | 9 / 7 | **LUTs: 2 (50 trees × depth 4), 3 (50 trees × depth 3), 4-6 (20 trees × depth 3)** | LUTs or links: 5-9 | DSPs: 1-2 |

- **At 25 Gb/s the links limit the board to 2 slices whatever the logic.** At 56 Gb/s the links allow 4-5 and the
  logic decides: 3 slices with the 50 trees × depth 3 ranker in the high-cost case, 4-5 only in the low-cost case or with the
  20 trees × depth 3 ranker. At 112 Gb/s the links allow 7-9 but the LUTs hold the board to 2-6 in the high-cost case and 5-9 in
  the low-cost case.
- **The physicist's "3-4 plausible" is reached at 56 Gb/s** with the 50 trees × depth 3 ranker (3) or the 20 trees × depth 3 ranker (4-5),
  track MVAs as trees. **9 needs 112 Gb/s links, 12,000 clusters, the low-cost implementation of the forests and
  the 20 trees × depth 3 or 50 trees × depth 3 ranker, and the track MVAs as trees.**
- **Track MVAs as a network are the hard limit:** at 3,000 multiplications per track and two pipelines per slice the
  DSPs allow 1-2 slices at any line rate; own pipelines sized for full links are what makes this expensive (every
  pipeline must take a track every clock).
- All logic figures are per slice with two full-rate pipelines; the VP1802's LUT and DSP totals are unverified.

**4. Raw clusters buffered, unpacked just in time** (the physicist's point).

*Raw buffer.* One first-in first-out store per input lane, 32-bit clusters two to a 72-bit UltraRAM word
(4,096 words per block), holding up to 4 µs (about 10 events).
- Content: 10 events × 12,000-16,000 clusters × 32 bits = 3.8-5.1 Mb, 14-18 blocks if it were one memory.
- **What sets the size is the width, not the content.** A 25 Gb/s lane delivers 312 clusters in 108 clocks, 2.9 per
  clock, i.e. 1.45 words per clock: it needs two blocks written in alternation. A 56 Gb/s lane needs 4 blocks, a
  112 Gb/s lane 7. Read-out must run at the event's full rate again (111-148 clusters per clock), which the same
  blocks give.
- Raw buffer: **78-104 blocks per slice at 25 Gb/s (39-52 lanes), 72-92 at 56 Gb/s, 63-84 at 112 Gb/s.**

*When to unpack.* The track finder's latency is fixed, so the board knows when an event's tracks will arrive.
- Preprocessing is pipelined, 12-25 clocks per cluster; replaying an event from the raw buffer takes one period
  (108 clocks) at the arrival rate.
- The sorted list needs the whole event before it can be sorted: 108-216 clocks more.
- The tracks then read that event for about 1.7 periods (104 tracks per link over 104 clocks, plus the chain up to
  the second fetch).
- So an event exists in unpacked form for about 108 + (108-216) + 180 = 400-500 clocks, **4-5 events at once
  instead of 7-9**: 2-3 in replay and sort (one copy), 2 readable by the tracks and 1 being completed (two copies,
  one per pipeline).

*UltraRAM per slice* (blocks of 288 kb; VU13P has 1,280):

| organisation | unpacked on arrival (before) | raw buffer + just-in-time unpacking | note |
|---|---|---|---|
| sorted list + per-cell pointer | about 70 | raw 63-104 + unpacked 30-45 = **about 95-150** | the 72-bit store shrinks from about 70 to 30-45 blocks, but the raw buffer's width costs more than that saves |
| simple grid | 480-770 | raw 63-104 + grid 420-770 = **about 480-870** | no gain in UltraRAM: the grid's block count is set by its number of parallel memories (4 × K per surface, two copies), each at least one block, not by the events held |
| simple grid in block RAM | about 4,100 block RAMs (more than the VU13P's 2,688) | raw 63-104 UltraRAM + **about 1,400 block RAMs** | with 3 events instead of 9 the grid fits block RAM; it then takes half of a VU13P's block RAM per slice |

- **Limits.** The read-out width from the raw buffer (above); the sort needing a whole event, which fixes the
  lead time at 2-3 periods (0.9-1.4 µs) before the tracks; the preprocessing lanes themselves are unchanged
  (118-147 clusters per clock at the 99.9 % point).
- **Reading of the result.** Holding the clusters raw does what was intended for the unpacked store (fewer events,
  less 72-bit memory, and it makes a block-RAM grid possible), but it does not lower the UltraRAM total of the
  sorted-list form, because a raw buffer that can be written and replayed at 100 or more clusters per clock is
  itself 63-104 blocks. Memory still does not bind with the sorted list: about 95-150 blocks per slice.
- A raw buffer at the arrival side only (clusters delayed upstream of the board) would avoid that cost; that is
  outside this board.

### Revision of 2026-11-24, continued: measured track-MVA designs in the budget

Source: the shared-network study for AAAA (`track-mvas-unattached-clusters/SHARED_NETWORK.md` and
`/Volumes/WDMac/smartpixels_scratch/track_mva_shared_network/designs_compact_AAAA.md`), costs per time slice at
1.93 tracks per clock [estimated there]. They replace my placeholders.

| track-MVA design | multiplications per track | DSPs per slice | LUTs per slice | clocks |
|---|---|---|---|---|
| all trees (six × 2 windows + the start-radius forest at 12 thresholds) | 0 | 0 | **842k** (corrected; 421k was one copy) | 14 |
| **recommended: six-output network (8 bits, distilled) + clean-track trees** | 1,554 | 2,583 | **98k** (corrected; 82k had one copy of the trees) | 33-46 |
| all in one network (8 bits) | 6,072 | 10,052 | 229k | 36-50 |

- **My earlier "track MVAs as trees" rows undercounted:** 154k LUTs from 6,400 comparators, against 421k measured,
  of which about 320k is the start-radius MVA evaluated at 12 radius thresholds in parallel. Corrected here.
- **Corrected 2026-11-24 16:40 (confirmed by the shared-network agent):** its tree LUT figures were one copy of each
  forest; per time slice (two full-rate pipelines) they are 841,608 (all trees) and 98,302 (recommended design); the
  all-in-one network's 228,581 and every network DSP figure already covered both pipelines. The table below uses the
  corrected figures.
- Not counted (as in that study): INT8 packing of two products per DSP, which would halve the network's DSPs.

**Cluster preprocessing on DSPs or in tables.** The preprocessing study [F: `CLUSTER_PREPROCESSING.md`, resources of
the lanes] gives 770-1,900 DSPs per slice with alignment and curvature as arithmetic, and **about 0-300 with ideal
geometry, the direction and the module transforms as table lookups and shift-and-add rotators on the discs**; the
tables then take 240-1,250 block RAMs per slice. The SmartPixels outputs are 4-7 bits each, so most per-cluster
transforms can be tables; the per-module alignment is the part that needs arithmetic. Below: "tables" = 0-300 DSPs,
"arithmetic" = 300-1,900 DSPs. With the network on DSPs this choice moves the slice count by about one.

**Time slices per VP1802 board** [E]. Own two pipelines per slice; 96-bit track input; 120 links at the stated line
rate for clusters and outputs (track inputs at 25 Gb/s); LUTs to 70 % of 3.36M and DSPs to 14,352 (**both totals
unverified**); per slice: the ranker forests of both steps, the track MVAs, cluster lanes 60-220k LUTs; fits 280
DSPs (top choice) or 2,340 (inner top, second or skip, sized for 8 surfaces); preprocessing as above. Entries are slices for
12,000 / 16,000 clusters; ranges come from the cluster-lane LUTs and the two preprocessing forms.

| track MVAs | fit | ranker, cost case | by LUTs | by DSPs (tables / arithmetic) | 25 Gb/s | 56 Gb/s | 112 Gb/s |
|---|---|---|---|---|---|---|---|
| all trees | top choice | 20 trees × depth 3, high | 1-2 | 24-51 / 6-24 | 1-2 / 1-2 | 1-2 / 1-2 | 1-2 / 1-2 |
| all trees | top choice | 20 trees × depth 3, low | 2 | same | 2 / 2 | 2 / 2 | 2 / 2 |
| all trees | top choice | 50 trees × depth 3, high | 1 | same | 1 / 1 | 1 / 1 | 1 / 1 |
| all trees | top choice | 50 trees × depth 3, low | 1-2 | same | 1-2 / 1-2 | 1-2 / 1-2 | 1-2 / 1-2 |
| all trees | top choice | 50 trees × depth 4, high | 1 | same | 1 / 1 | 1 / 1 | 1 / 1 |
| all trees | top choice | 50 trees × depth 4, low | 1-2 | same | 1-2 / 1-2 | 1-2 / 1-2 | 1-2 / 1-2 |
| all trees | inner top, second or skip | as above | as above | 5-6 / 3-5 | same as top choice | same | same |
| **recommended** | **top choice** | 20 trees × depth 3, high | 4-7 | 4-5 / 3-4 | 2 / 2 | 3-5 / 3-4 | 3-5 / 3-5 |
| recommended | top choice | 20 trees × depth 3, low | 6-10 | same | 2 / 2 | 3-5 / 3-4 | 3-5 / 3-5 |
| **recommended** | **top choice** | **50 trees × depth 3, high** | 3-4 | same | 2 / 2 | **3-4 / 3-4** | **3-4 / 3-4** |
| recommended | top choice | 50 trees × depth 3, low | 5-7 | same | 2 / 2 | 3-5 / 3-4 | 3-5 / 3-5 |
| recommended | top choice | 50 trees × depth 4, high | 2 | same | 2 / 2 | 2 / 2 | 2 / 2 |
| recommended | top choice | 50 trees × depth 4, low | 4-6 | same | 2 / 2 | 3-5 / 3-4 | 3-5 / 3-5 |
| recommended | inner top, second or skip | any ranker, either case | 2-10 | 2 / 2 | 2 / 2 | 2 / 2 | 2 / 2 |
| all in one network | either | any ranker, either case | 1-6 | 1 / 1 | 1 / 1 | 1 / 1 | 1 / 1 |

(Links alone allow 2 / 2 at 25 Gb/s, 5 / 4 at 56 Gb/s, 9 / 7 at 112 Gb/s.)

**Which resource binds for the recommended design, at each line rate:**
- **25 Gb/s: the links, 2 slices**, for every ranker and fit.
- **56 Gb/s: the DSPs, 3-4 slices with the top-choice fit** (4-5 if the preprocessing is tables, 3-4 if it is
  arithmetic; the links allow 5 / 4); with the 50 trees × depth 3 ranker in the high-cost case the LUTs bind at the same 3-4;
  with 50 trees × depth 4 in the high-cost case the LUTs bind at 2. With the inner top, second or skip fit the DSPs bind at 2.
- **112 Gb/s: the DSPs, 3-5 slices with the top-choice fit**; same pattern; the links (9 / 7) no longer matter.
- **The inner top, second or skip fit costs the board one to three slices** once the network is on DSPs: its 2,340 DSPs per slice
  are mostly the nine χ² values at the largest surface pattern. The inner top or second (816 DSPs) gives 3-4 with tables and
  2-3 with arithmetic; INT8 packing of the network would give 7-9 (top choice, tables) and 3 (inner top, second or skip).
- **All trees** are bound by LUTs at 1-2 at every line rate (with the corrected 842k the LUTs bind before the links
  even at 25 Gb/s for most rankers); **all in one network** by DSPs at 1.

**Latency of the full chain** [E] (rank-then-fit with the one-pass fit and the sorted-list store: 91-112 clocks with
the top choice, 104-127 with the inner top, second or skip; then the track MVAs):

| track MVAs | top choice | inner top, second or skip |
|---|---|---|
| all trees (14 clocks) | 105-126 clocks, 0.44-0.53 µs | 118-141, 0.49-0.59 µs |
| **recommended (33-46 clocks)** | **124-158 clocks, 0.52-0.66 µs** | **137-173, 0.57-0.72 µs** |
| all in one network (36-50) | 127-162, 0.53-0.68 µs | 140-177, 0.58-0.74 µs |

All inside the 1 µs target.

### Not done in this section

- Input bit widths (12, 10, 8) for the ranker.
- The VP1802 figures are from memory and unverified; the vendor tables could not be read here.
- The track MVAs were not trained on the fit's outputs (another agent's task); their network sizes are placeholders.
- Design (b) for occupancies between the measured points is interpolated from the utilisation, not emulated.

## Resources [M]

**First full training** (d0, nearest first, 300 trees × depth 4, 91,533 tracks × 966 inputs; started 21:44:37 CST):
- peak resident memory **1.116 GB**;
- wall time **25.8 s** (22.0 s of it training), 3 threads;
- internal disk free **22,636 MB before, 22,635 MB after**; swap in use 1,758 MB before and after.

**All 71 full trainings together:** about 82 minutes; each 18-138 s of training.

**The 1.5 GB limit was exceeded by 11 trainings, all at depth 8:** 1.65-1.99 GB peak (the largest: z0, arrival
order, 1000 trees, 1.989 GB). Every other training stayed at 0.72-1.34 GB.
- Why it happened: I sized depth 8 from a 50-tree test (+0.13 GB over the input matrix) and then ran the scan without
  measuring a full depth-8 training first. The scan driver read the disk before every training but had no memory
  stop. The histogram memory of deep trees grows with the number of nodes × 966 inputs × 256 bins.
- What was seen: internal disk free stayed at 22.61-22.65 GB throughout; no job failed.
- Depth 8 lies outside the 5-output budget (28 trees) in any case. Nothing further will run at depth 8 with these
  settings.

**Part C (after the limit became a hard stop).** Every job ran through `run_guarded.py`: it refuses to start below
12,288 MB of free internal disk or while another guarded job runs, polls the job's resident memory every 0.3 s and
kills it above 1.4 GB. Each new configuration was run short first.
- More than 40 guarded runs. **One was killed at 1.44 GB** (the first full ranker training, 23:21:21, 5.8 s in): it loaded all
  surfaces' candidates at once. I restructured it to one surface at a time; the rerun peaked at 0.92 GB.
- Peaks of the completed jobs: ranker trainings 0.85-0.98 GB (10-23 s each); the fit and evaluation 1.11 GB (53 s);
  candidate lists 0.29-0.67 GB.
- Internal disk free 22,605-22,613 MB throughout Part C.

**Part B.** All jobs under the same guard; no job was killed. Peaks: step 2 (ranker training, fit, evaluation)
0.92-1.21 GB, 18 s each; candidate lists of the narrowed window 0.96-1.15 GB, 21-26 s; everything else below 0.95 GB.
Internal disk free 22,594-22,609 MB. Outputs now 3.3 GB on WDMac.

**Follow-up 1.** Four guarded jobs, none killed: two step-2 reruns (0.90 and 0.96 GB, 18-20 s) to store the chosen
clusters, the comparison itself (0.92 GB, 29 s) and one table (0.33 GB). Internal disk free 24,219-24,223 MB.

**Follow-up 2.** Guarded jobs; **one was killed at 1.48 GB** (the first full run of the broken-line model, which
held the per-track matrices of all 134,000 training tracks at once; 7.8 s in). I changed it to chunks of 15,000
tracks; the rerun peaked at 0.83 GB. Other peaks: the fixed-table and leave-out comparison 1.06 GB (183 s), the
ladder-group tables 0.91 GB (48 s), two step-2 reruns 0.82-0.89 GB. Internal disk free 24,141-24,182 MB. The CMSSW
area was read only (one source file, one header, one JSON payload).

**Hardware-form line.** Guarded jobs, none killed: two step-2 runs on the validation file (0.75-0.83 GB, 15 s), the
short test (0.74 GB, 147 s) and the full run (1.02 GB, 224 s). Internal disk free 24,117-24,190 MB. One PDF of the
broken-lines paper (130 kB) was saved by the fetch tool under the session's tool-results folder on the internal
disk; I did not choose that location.

**Mixed training.** All jobs guarded. **One was killed at exactly 1.40 GB**: the first form of the final evaluation,
which handled both rankers in one process, 230 s in, while on the second ranker. It had already printed the 20 trees × depth 3
test numbers; I split the evaluation into one job per ranker, and the rerun reproduced those numbers identically
(peaks 1.29-1.31 GB, 201 s each; the comparison with the previous chain 0.98 GB, 162 s). The chain itself (forests
of both steps, windows, candidates, choices on four evaluation sets, for two rankers): 22 jobs, peaks 0.30-1.06 GB,
5 minutes in all. Internal disk free 24,055-24,148 MB. Outputs on WDMac 3.7 GB.

**Other machine facts.**
- Internal disk free: 12,625 MB at the start (21:33), 22,749 MB from 21:37 on (not caused by this study), 22,611 MB
  at the end. `df -m /` was read before every job; every script refuses to start below 12,288 MB.
- Another agent's training processes (`standard_retrain.py`, three processes) were running on the machine during the
  scan. They were not touched. This study ran one process at a time.
- Outputs: 2.4 GB (2.1 GB after Part A) under `/Volumes/WDMac/smartpixels_scratch/direct_regression_bdt/` (limit 5 GB). Nothing deleted;
  dry-run outputs carry `_dry`, `_onefile` or `_memtest_dry` in their names.
- Each script was dry-run on 5 events and then on one file under `/usr/bin/time -l`: table builder 0.86 GB per file;
  training on one file 0.67 GB; tree statistics 0.46 GB; evaluation 0.57 GB.

## Choices made, and what each traded away

1. **Global-frame differences instead of module-local x, y, α, β.** Gained: reuse of the validated occupancy
   projection. Traded away: exact equality with what firmware would form per module.
2. **H→ττ left out of the training.** The binned training matrix costs about 1.1 GB for the 91,533 TTbar tracks; five
   H→ττ files (43,000 tracks more) would pass 1.5 GB. Traded away: 47 % more training tracks, worth an estimated
   3-6 % in width by the learning curve [E].
3. **256 histogram bins per input.** Traded away: more than 255 thresholds on one input (see sparsity).
4. **Pseudo-Huber loss with a slope chosen on the validation file at one size.** Traded away: a per-size tuning.
5. **Two learning rates only, and sizes with fewer trees read from the same forest.** Traded away: a separately tuned
   forest per size; the 100-tree and 300-tree numbers could be a little better with their own tuning.
6. **No 2000-tree point at depth 6-8** (as allowed by the task), **no-angle scan for nearest-first filling only**,
   **the other three parameters at learning rate 0.1 and nearest first only.**
7. **Nearest-first distance with a sum of squares and the 68 % widths.** Not compared with the cheaper "larger of
   the two scaled differences".
8. **Flat-|d0| weights were added after seeing the scan.** They are outside the pre-declared grid and do not change
   the verdict.
9. **Empty slots kept as the value −1e9, as ruled.** Storing them as missing values (each split then learns which
   side an empty slot goes) was tested for memory only; it saved nothing and was dropped.

Part C:

10. **Fit coefficients from the TRUE own clusters of the training tracks**, not from the ranker's choices (the task
    text said "the chosen clusters"). Gained: one coefficient set for every ranker and for the truth-chosen ceiling,
    and no wrong clusters in the least squares. Traded away: coefficients tuned to a ranker's own mistakes.
11. **H→ττ training files used for the coefficients** (they cost no memory there), not for the rankers.
12. **Nearest, not top-ranked, outer cluster in the outward-aware inputs.** Gained: all surfaces scored in parallel.
    Traded away: the outer reference is wrong in 3-18 % of IL2-IL4 crossings.
13. **Which combinations to form** (the surfaces with the closest two scores) and **the χ² as a quadratic form of the
    differences**: my definitions; others are possible.
14. **A score threshold and the leave-out variant were added to what was asked**, both tuned on the validation file
    (the leave-out price on a sum that includes displaced d0). The leave-out variant was added after seeing the
    displaced-track numbers on the test files; its settings were still chosen on the validation file.
15. **Two-pass fit** instead of the plain one: 26 k instead of 10 k multiplications, for 1-7 µm at the ceiling.
16. **No ranker size between 20 trees × depth 3 and 50 trees × depth 4**, which is where the high-cost budget ends.

## What the Part A numbers said about Parts B and C (reasoning written before Part C; kept as written; Part A is the earlier, abandoned attempt)

- A forest handles "cancel one input" well (prompt d0) and "pick the right cluster among many and combine two layers
  linearly" badly (z0, displaced d0). That is the hardware document's section 6 expectation.
- The two-step form attacks the picking: after step 1 the IL1 window should be much narrower. But its step 1 must
  deliver z0 and tan λ from IL3 and IL4 by exactly the kind of linear combination that came out poorly here (tan λ:
  5.8-6.1 against seedlessRefit's 2.6). Part B's narrower window will show whether that is good enough.
- The ranking form attacks both: trees only choose, the linear step does the arithmetic.

## Not done

- Follow-up 2: see "What is not done in follow-up 2" in its section.
- Follow-up 1: two options on all four layers was costed only.

- Part B: the window was sized for 98 % only (no 99 % variant); no pre-selection or separate treatment of the 15 %
  of tracks without an outer cluster; step 1 with more than one combination; the as-specified tree-regression step 1 only as the
  one-line comparison (its narrowed window and step 2 were not built).
- Part C and B: a small tree model as the final ranking; the angles as fit inputs; quantised scores, coefficients
  and inputs; the top-ranked instead of the nearest outer cluster in the outward-aware inputs; the H→ττ files as a
  test sample; ranker sizes between 20 trees × depth 3 and 50 trees × depth 4; more events.
- Part A: more than 256 bins; normalised differences as extra inputs; a pre-selection before the slots; quantised
  inputs and leaves.
- Firmware: nothing was synthesised; every LUT, multiplication and clock number is an estimate.

## Choices for the physicist after follow-up 2

1. **Adopt broken-line coefficients with ladder groups as the fit.** 985 sets instead of 312, a one-pass fit, 22 µm
   and 92 µm with the top choice (50 trees × depth 4) instead of 26 µm and 103 µm. Or keep the regression-fitted fit.
2. **Ejection rule.** The frozen price of 100 on the broken-line χ² (20.5 µm, 85.6 µm, 485 µm, 0.8 % of own clusters
   dropped), the model's 9.21 (22 µm, 95 µm, 399 µm, 6.6 % dropped), or a value in between chosen on files not yet
   looked at. All three were measured with per-track coefficients only.
3. **Next measurement, if wanted:** the ejection on the ladder-group tables (the hardware form), and coefficient
   sets from the model for the bins that had no training tracks. About 1-2 hours [E].

## Choices for the physicist after Part B

1. **Step 1 of the two-step form.** Done here: ranker plus fixed-coefficient fit on IL3, IL4, ID3, ID4 (the
   coordinator's choice). As written in the task: a tree regression of five parameters; measured only as a one-line
   comparison (prompt z0 869 against 554 µm, tan λ 6.5 against 5.4 × 10⁻³ after step 1), not carried through step 2.
2. **Ranker size.** Depth 20 trees × depth 3: 9 % of a VU13P, 28 µm and 110 µm with top on every surface. Depth 50 trees × depth 4: 41 %, 26 µm and 103 µm.
3. **Combinations in the two-step form.** top on every surface (about 175 multiplications); top or second on the 3 closest-scored surfaces (8) (about 1,360) for 1-2 µm and a
   20 % narrower 95 % width; or the 9 with leave-out (about 1,400), the only one that moves displaced tracks
   (670 → 596 µm).
4. **One stage or two.** One stage with top or second on the 3 closest-scored surfaces (8): 0.36-0.43 µs, 236 forests. Two steps with top on every surface: 0.46-0.55 µs, 48
   forests. All estimated.
5. **Slots.** 8 / 4 / 8 / 4 on both the outer and the inner surfaces, filled nearest first, in place of the ruled
   64 / 32 / 16 / 4 (and 64 / 32 / 16 / 8 on the discs). In the one-stage form the ruled counts stay.
6. **The † settings.** Accept the score threshold (0.1) and the leave-out price (100) as they are, or have them
   re-chosen on files that have not been looked at (TTbar 4 and 6 are protected; new files would be needed).

## Choices for the physicist after Part C (superseded where Part B answers them)

1. **Which ranker size to carry forward.**
   - Depth 20 trees × depth 3, outward-aware: fits the high-cost case (45 % of a VU13P); 32-37 µm and 124-126 µm with
     combinations.
   - Depth 50 trees × depth 4, outward-aware: 28 µm and 106 µm with combinations; 212 % of a VU13P in the high-cost case, about
     54 % in the low-cost case [E]. Needs either the low-cost implementation or fewer slots.
2. **How many combinations.** Top on every surface (97 multiplications, no χ²), top or second on the 3 closest-scored surfaces (8) (about 1,280), or the 9 combinations with
   leave-out (about 1,300, and the only variant that helps displaced tracks). top or second on the 4 closest-scored surfaces (16) buys 0-2 µm over top or second on the 3 closest-scored surfaces (8).
3. **Part B as specified, or adapted.** Step 1 as a tree regression (as written in the task), or step 1 as the
   ranker plus linear fit on IL3, IL4, ID3, ID4. Either way the deliverable is the narrowed-window occupancy and the
   slot count for IL1, IL2, ID1, ID2.
4. **Displaced tracks.** Accept 660-700 µm (leave-out combinations) against seedlessRefit's 365 µm, or ask for a
   dedicated treatment (for example a score threshold or price tuned for them, or a ranker trained with displaced
   tracks weighted up). Not explored. (Explored 2026-11-24 for the price and the threshold: see "A leave-out price
   that depends on how displaced the track looks".)

## Code and data

- Code: `/Users/nmangane/smartpixels/scratch_local/direct_regression_bdt/`
  - `drb.py` (definitions), `build_table.py` (inputs, labels, slots), `cache_x.py` (plain input matrices),
    `check_slots.py` (slot rates, references), `train.py` (one forest), `run_scan.py` (one training at a time),
    `tree_stats.py`, `evaluate.py`, `report.py`;
  - Part C: `run_guarded.py` (memory and disk guard), `build_cand.py` (candidate lists), `rank.py` (scoring
    forests, own-cluster rates), `fitc.py` (linear fit, combinations, evaluation), `report_c.py`;
  - Part B: `partb.py` (step 1, narrowed windows, candidates, occupancy, step 2), `report_b.py`;
  - follow-up 1: `fu1.py`; follow-up 2: `fu2.py`, `fu2b.py`, `fu2c.py`; hardware-form line: `fu3.py`;
  - mixed training: `fu4.py`, with the roles switched by `DRB_SPLIT=mixed` in `drb.py`.
  - The occupancy study's `window_occupancy.py` and the earlier `common.py` are imported, not modified.
- Data: `/Volumes/WDMac/smartpixels_scratch/direct_regression_bdt/` (`tables/`, `models/`, `eval/results.json`,
  `eval/tree_stats.json`, `eval/partc_results.json`, `eval/rank_rates.json`, `logs/`, `logs/guarded_runs.log`).
- Figures: colours are the reference categorical palette in fixed order, with line style and marker as a second
  encoding; the palette's colour-blind check could not be run (no Node.js on this machine).
