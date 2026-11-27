# BR-GBL coefficient sets and the covariance-set number: independent design review

2026-11-27. Reviewer: Claude Fable 5.2, a different model family from the one that designed the tables. Desk review
plus two light measurements on the exported payload and the reference line's stored outputs (no training, no CMSSW).

The physicist's question: "Is this just going to keep escalating? Was this design well-considered?"

Labels: **[M]** measured in this review; **[R]** read in a document or in the code; **[E]** estimated.

---

## Answers first

1. **Will the count keep escalating? Yes, as the design stands.** Two rules make it so, and neither is physics:
   - every refinement of the fit is expressed as one more bit of the table address, so the table multiplies each
     time;
   - the 192-bit word and the board memory are sized by "how many sets exist", a number that nobody controls.

   The three jumps so far were mostly not growth, though. 7,543, 10,194-18,767 and 38,761 are counts of
   **different populations** of the same table (section 1). The 38,761 is the first count of what a track *can*
   address; the earlier ones counted what a few files *did* address. It is still not a ceiling.

2. **Was it well-considered? The fit and its key: yes. The size of the table and the number in the word: no.**
   - The key is not bloated. Every dimension but two carries real resolution information [M, section 2], and the
     sets are not redundant: merging within 1 % in σ removes only 10 % of them [M].
   - What was not thought through is completeness. The word's field and the board memory were sized on sets *seen
     in a sample*, while `ALGORITHM.md` appendix C.4 already listed the complete-table count as an open question.
     The "upper bound" of 18,767 was a sample count times 8, not a bound [R].
   - A fit table's internal index was also put into an output word with no named consumer (section 4).

3. **Recommendation** (section 5):
   - **Take the set number out of the word.** Nothing downstream needs it, and on the 28 % of tracks that sit on
     model-computed sets the covariance it points to is not calibrated [M].
   - **Make the board table a fixed depth with an address map**, filled offline: the most-used keys keep their own
     set, every other key is mapped to the nearest stored set of its pattern. The depth is then a budget that key
     changes cannot move. With 8,192 sets, 96.8 % of validation and test tracks keep their own set and 0.4 % of all
     tracks lose more than 10 % in σ [M, model calculation; the chain measurement is the first thing to do].
   - **CMSSW keeps the ruled plan:** the C++ model makes any set on first use. The count does not matter there.

4. **The decision needed now** is only the word's field (section 5, four options). The board table is a second
   decision that does not block the port.

---

## 1. Why the count escalated

### The numbers are counts of different things

| number | what was counted | on what | label |
|---|---|---|---|
| 7,139 | 985 sets from training tracks + 6,154 sets the code made when a test run first asked for them; key without the z0 class | the test files of the earlier chain | R (`TRAINING_STUDY.md`, `OUTPUT_FORMAT.md` 1g). **The 13-bit field was sized on this.** |
| 7,543 | sets the base fits addressed, final key with the z0 class | the 5 validation and test files | R (`ALGORITHM.md` 6b; the port line's own record says 7,548) |
| 10,194 | a statistical estimate of how many sets *such files* would address with unlimited statistics. The source calls it a lower-bound estimator | the same 5 files | R (`FIX_PACKAGE.md`) |
| 18,767 | the 4,991 sets a sample addressed before the z0 class, with the disc ones multiplied by 8 classes | a sample count times a factor | R (`FIX_PACKAGE.md`: "today's 4,991 sets × 2^bits"). **Not a geometric bound. The board memory and the 15-bit ruling used it as one.** |
| 11,963 | sets addressed by the base fits (10,370) plus the kept patterns' own sets | all 13 role files | R (`PORT_LOG.md`) |
| 10,270 | distinct keys of the kept pattern, one per track | 190,282 tracks of the 13 role files | M |
| **38,761** | keys a track can reach by geometry: a grid of OT tracks, the crossing rule, every sub-pattern, every ladder code, every z0 class | no sample; an enumeration | R (exporter); recount of the payload 38,766 with the 5 extra addressed keys [M] |
| 539,968 | every combination of the key's fields | arithmetic | R |

So the "escalation" from 7,543 to 38,761 is the step from *seen in 5 files* to *reachable*. No number before the
exporter's was a statement about what the hardware must hold.

### Is 38,761 a ceiling for today's key? No.

- **5 addressed keys already lie outside it** [R, `PORT_LOG.md`]. They come from projections that step 1 moved far
  from the OT track; no fixed margin bounds that.
- **It is a sampled enumeration** [R, `export_cmssw.py`]: a grid in |η|, z0 within ±20 cm and 14 pT values, with fixed
  margins of ±0.3 cm and ±0.02 in |η| for the projected track. Wider margins give more keys.
- **The only true ceiling of this key is the 539,968.**
- **The keys tracks actually use are still growing with statistics** [M]: 8,909 distinct kept keys after the 8
  training files, 10,270 after all 13. Of the keys seen on the 5 validation and test files, 17.9 % never appeared
  on the 8 training files; they hold 2.5 % of the tracks. 2,600 keys have exactly one track.

### Would it grow again?

| change | effect on the count | label |
|---|---|---|
| another sample (pileup, displaced signals) | the *addressed* count rises toward the reachable one; the reachable count does not move | M (growth above) |
| quantization scenario, angle scenario | none on the count: the fit uses no angles and the key has no such field. Each scenario has its own table of the same size, with other values | R (`ALGORITHM.md` 6a; `CMSSW_PORT_PLAN.md` table "per scenario"); the narrowed-window file is per scenario and enters "window defined", so a few keys can differ |
| detector scenario | same key definition; the list of reachable patterns follows the geometry, so the count changes but stays of this order | E |
| z0 class boundaries | they are quantiles of the training tracks, so a retraining moves them and with them the list of reachable keys | R (`fixchain.py`) |
| \|η\| bins of 0.05, or 8 pT bins | about × 1.8-2 each (halving each today gives 22,043 and 19,386) | M |
| disc sub-plane bits (fit review, finding 10; the code exists, switched off) | up to × 4 for each disc in the pattern | R, E |
| a pT split at 20 GeV (fit review, finding 9) | about × 1.25 | E |
| more ladder groups once real alignment is used (`TRAINING_STUDY.md`, "not measured") | × 1.5 or more per barrel surface | R, E |

Every physics refinement on record is an address bit. That is the escalation mechanism.

---

## 2. Was the key well-considered?

### What a coefficient set is

- **Every set, "from training tracks" or "model-computed", comes from the same closed-form model** [R, `fu3.py`,
  `fixchain.ZFull.make`]: the OT prior, the material, the measurement errors. Those are fitted once, globally.
- A set "from training tracks" is that model averaged over the real tracks of the key (at least 20). A
  "model-computed" set is the model at one imaginary track at the key's centre.
- So **the table is a tabulation of one continuous function** of the track's geometry and momentum, in five
  coordinates (|η|, pT, z0, the ladder radii, the pattern). Nothing in a set is learned per set. A table of a
  five-dimensional function is large by nature.

### Which key dimensions carry information

The test: tracks of one set are fitted with the neighbouring set in one dimension. The loss follows exactly from the
two sets (added variance = (K′ − K) Cov(x) (K′ − K)ᵀ; the same algebra reproduces the stored set covariance with a
median difference of 0.4 % in d0 and below 0.02 % in the other four). Weighted by the 190,282 tracks; "largest" is over the five parameters. [M]

| key dimension, one step | σ increase, median (90 % point) | mean χ² shift, median | reachable keys with the dimension reduced | verdict |
|---|---|---|---|---|
| IL1 ladder bit | +45 % (+79 %); d0 +39 %, z0 +36 % | +10 % | 16,170 with no ladder bits at all | essential |
| IL2 ladder bit | +12 % (+18 %) | +20 % | 24,222 with IL1's bit only | needed |
| IL3 ladder bit | +1.1 % (+4.7 %) | +16 % | 32,430 with IL1's and IL2's bits only | little in the estimate; some in χ² |
| IL4 ladder bit | +0.4 % (+4.0 %) | +5 % | (same) | little |
| \|η\| bin (0.1) | +4.9 % (+34 %) | +3 % (10-90 %: −17 to +64 %) | 22,043 at 0.2 | needed; 0.1 is not too fine |
| pT bin | +2.0 % (+5.6 %) | **+79 %** | 19,386 with 2 bins | needed for the χ² scale |
| z0 class (disc patterns) | +3.5 % (+41 %) | +15 % (90 %: +100 %) | 16,120 without it | needed in the tails (it fixed the IL3 barrel-end skips) |

- These are the losses with the *wrong* neighbouring set. Dropping a bit and storing the average set costs about a
  quarter of the variance effect on every track [E].
- **Only the IL3 and IL4 ladder bits buy little**, and removing them saves only 16 % of the sets.
- **The real multiplier is the sub-patterns** [M]:
  - if each geometric cell stored only its largest pattern, 3,960 keys would remain (704 without ladder codes);
  - the other 90 % of the sets exist for tracks that miss a cluster on a crossed surface;
  - 78.8 % of the tracks have a kept cluster on every crossed surface and use 3,570 keys. The 21.2 % with one or
    more empty crossed surfaces account for the other 6,700 used keys, and for most of the 38,761 reachable ones.

### How many sets tracks need

Kept key per track, 13 role files, 190,282 tracks, 10,270 distinct keys [M]:

| share of tracks | 50 % | 80 % | 90 % | 95 % | 99 % | 99.9 % |
|---|---|---|---|---|---|---|
| keys needed | 479 | 1,831 | 3,343 | 4,997 | 8,368 | 10,080 |

- 82 % of the used keys (8,464) hold fewer than 20 tracks each, and together 20 % of the tracks.
- **By the table's own training count** (matched training tracks with true own clusters): 28.5 % of the tracks sit on
  model-computed sets (fewer than 20), 14.1 % on sets of 20-49 tracks, 18.8 % on 50-99, 38.6 % on 100-499 [M].
- **Out of sample** (the 5 validation and test files against the 8 training files, all chain tracks) [M]: the share
  of tracks whose key has fewer than N tracks on the training files is 2.5 % (N = 1), 10.5 % (5), 28.5 % (20),
  63 % (100).

About a quarter of the reachable keys were used at all, and under a tenth carry 90 % of the tracks.

### What a model-computed set for a never-seen key means

- **It is the best linear estimate for one track at the key's centre:** |η| at the bin centre, pT of 2.4, 3.8, 6.8 or
  15 GeV, the class's median z0, zero d0, the ladder's median radius, the disc's mean z, both charges averaged [R].
- **When the clusters are right, it fits as well as a training set in the core** [M, truth for evaluation only,
  matched validation and test tracks whose kept clusters are all own; not paired, different tracks]: d0 and z0 core
  34.6 and 79.7 µm on model-computed sets against 33.7 and 79.0 µm on training sets. The earlier paired number is
  4-8 % wider than per-track coefficients on those tracks [R, `TRAINING_STUDY.md`].
- **Its covariance is not right** [M, same tracks, pulls of the chain's fit with the set's variances]:

  | set of the kept pattern | tracks | pull core, d0 / z0 / 1/R / φ0 / tan λ | 95 % half-width (1.96 if Gaussian) |
  |---|---|---|---|
  | from training tracks, all kept clusters own | 50,741 | 1.01 / 1.03 / 0.89 / 1.00 / 1.01 | 2.0-2.4 |
  | model-computed, all kept clusters own | 16,299 | 1.12-1.20 / 1.18-1.19 / 1.03-1.09 / 1.11-1.15 / 1.12-1.13 | 2.7-5.0 |
  | from training tracks, all matched | 51,507 | 1.02 / 1.04 / 0.90 / 1.01 / 1.02 | 2.0-2.5 |
  | model-computed, all matched | 20,273 | 1.74 / 1.71 / 1.28 / 1.53 / 1.45 | 6-42 |

- **A rare key is often the mark of a wrong choice** [M]: a kept cluster is not the track's own on 20 % of the
  matched tracks on model-computed sets, against 1.5 % on training sets.
- **Many model-computed sets are made for a track that cannot exist** [M, with my simplified crossing test: barrel
  half-length and the disc radial range]: for 42 % of them (15,687 of 37,565) the centre track does not cross every
  surface of the pattern. The key is reachable only near a corner of its cell, and the set is evaluated at the
  centre. 3.3 % of the matched validation and test tracks sit on such sets.
- **Four exported sets are invalid** [M]: |η| 1.0-1.1, pT below 3 GeV, the outermost z0 class, patterns ID3, ID1+ID3,
  ID2+ID3 and ID1+ID2+ID3. Three have a P that is not positive definite and one a negative z0 variance. Their centre
  track meets ID3's plane at a radius of about 28 cm, where there is no disc. The exporter and the C++ model should
  check for this.

---

## 3. Alternatives

Resolution numbers marked "model" are the exact Gaussian calculation between sets; they do not include the effect on
the χ² choice among the 27 combinations.

| alternative | sets on the board | resolution | board cost | verdict |
|---|---|---|---|---|
| **today: every reachable key** | 38,761 and moving | reference | 1,110 UltraRAM per copy at the present 111 words per set; the budget drew 555 as 96-99 % of the worst region with one copy per region [E from R]. Storing each set at its own size needs 44 % of the numbers [M]; banked by pattern size about 800 UltraRAM per copy [E] | does not fit one copy per region on the VP1802 |
| coarser key: drop the IL3 and IL4 ladder bits | 32,430 [M] | about +0.3 % and +0.1 % in σ; χ² shifts of 16 % and 5 % on a wrong-ladder track [M, E] | − 16 % memory | harmless, far from enough |
| coarser key: \|η\| 0.2, or 2 pT bins, or no z0 class | 22,043 / 19,386 / 16,120 [M] | each undoes a measured gain (the z0 class is the fix package's main gain) | − 43 to − 58 % | no |
| merge sets equivalent within a tolerance | 34,864 at 1 % in σ; 28,358 at 2.5 %; 21,708 at 5 %; 15,710 at 10 % [M, greedy] | by construction | an address map | no: the sets are really different |
| factorized: each pattern's K as a mix of a few basis matrices | — | 4 bases: +81 % median; 8: +9 %; 12: +0.8 % [M, model] | × the number of bases in fit multipliers | no |
| parametrize in pT (K linear in 1/pT²) | about half | +0.7 % median, +1.5 % at the 90 % point [M, model, model-computed sets] | one more dot product per fit: about twice the fit's multipliers [E] | works, but trades memory for DSPs, which bind first |
| parametrize or interpolate in \|η\| | — | a bin from its two neighbours: +7 % median, +76 % at the 90 % point [M, model] | — | no: the crossing geometry changes between bins |
| interpolate in the z0 class | — | +0.1 % median, +2.6 % at 90 %, +38 % at 99 % [M, model] | as for pT | no: the tails are the reason the class exists |
| per-track broken-line solve | none | −4 µm prompt z0, χ² tail share 18 → 11 % [R] | 1,500-2,900 DSPs per pipeline, 0.5-1.0 µs [R] | unchanged: too expensive at Layer-1 time, but it is the only form with no table at all |
| **fixed-depth table with an address map** | a budget: 8,192 or 16,384 | 8,192 most-used keys of the training files: 96.8 % of validation and test tracks on their own set; 3.2 % mapped, median +2.0 %, 90 % point +12 %; 0.43 % of all tracks lose more than 10 %, 0.03 % more than 50 %; 0.012 % have no set of their pattern. At 4,096: 91.0 % on their own set, 8.9 % mapped, 1.7 % lose more than 10 %, 0.3 % more than 50 % [M, model] | 222 UltraRAM per copy at 8,192 (the originally budgeted figure), 444 at 16,384; the map is 0.5-9 Mbit, 2-32 UltraRAM or block RAM, and one more read (+1-2 clocks) [E] | **recommended** |
| drop the set number from the word | no effect on the table | none | frees 15 bits; removes a receiver table of about 10 Mbit (about 290 block RAM36) per receiving board [E] | **recommended** |

How the fixed-depth table works:
- Offline, all reachable sets are made from the model, as today. The most-used keys of a reference sample get their
  own entry. Every other reachable key gets, in the map, the stored set of the same pattern that loses least for it.
  A key outside the map uses a default entry of its pattern.
- On the board the key addresses the map, and the map addresses the table. The table depth never changes. A new key
  bit changes only the map.
- CMSSW can run either the complete model (reference) or the same map (the board's form), so the difference stays
  measurable.

---

## 4. The set number in the word

- **Who consumes it: nobody named** [R, `OUTPUT_FORMAT.md` 1g]. It is "optional" and only in the 192-bit word; its
  "useful part is the 10 correlations (for a vertex fit in the GTT, for example)".
- **The track MVAs that use the set's variances run on the SmartPixels board** and read them from the table directly
  [R, `CMSSW_PORT_PLAN.md`]. They do not need the number in the word.
- **A receiver would need the table itself:** 38,761 × 15 values, about 10 Mbit, reloaded whenever the fit table is
  rebuilt, and one per scenario [E].
- **What it would get is the weakest of the uncertainty estimates:**
  - on seedlessRefit residuals the bin-averaged model carried 0.060 nats for prompt d0 against 0.189 for the
    network's predicted width [R];
  - on the chain's own tracks the set's variances are calibrated on training sets and not on model-computed sets,
    which hold 28 % of the tracks (pull table above) [M].
- **The five predicted widths are already in the word.** The set number adds only the correlations.

**Is it needed? No.** If a consumer later asks for correlations, the stable form is not a table index:
- **a correlation class of 8 bits** [M]: 171 classes reproduce all 10 correlation coefficients of every set within
  0.1 (584 classes within 0.05, 47 within 0.2);
- with the five widths it gives a full covariance, and the receiver holds 256 × 10 numbers;
- its definition is frozen apart from the fit table, so its width cannot move.

**If it stays a table index,** the only stable width is the one of a fixed-depth table: 13 bits for 8,192 sets, 14
for 16,384. 16 bits number today's 38,761 reachable keys, but a disc sub-plane bit would take the count past 65,536 [E].

---

## 5. Recommendation

1. **The word: remove the covariance-set number** and return its 15 bits to the reserve (18 reserved). Keep the
   option of an 8-bit correlation class for the day a consumer asks.
2. **The board: a fixed-depth table with an address map,** 8,192 sets to start (the 222 UltraRAM per copy the budget
   first assumed), 16,384 if the chain measurement asks for it.
3. **CMSSW: no change to the ruled plan.** The C++ model makes any set on first use. Add the map later as a switch,
   to measure the board's form against the complete model.
4. **A rule for the future:** no new address bit without the coverage table (keys reachable, keys used, share of
   tracks on model-computed sets) next to its resolution gain.
5. **Repair:** the four invalid sets, and a validity check (P positive definite, variances positive) in the
   exporter and in the C++ model.

**What I would measure first, in this order:**
1. **The fixed-depth table in the Python reference chain** on the validation files, at 4,096, 8,192 and 16,384: the
   five decision columns, the share of tracks whose kept combination changes, and the IL3 left-out share at the
   barrel end. My numbers are the Gaussian model's and leave out the χ² choice.
2. **The choice of the stored keys on a wider reference sample** (another pileup, a displaced signal): how the 96.8 %
   moves.
3. **Once the network trained on the chain's tracks exists:** its five widths against the set's variances on the
   same tracks, to confirm that the set number adds nothing.

**The decision the physicist needs to make now (the word's field; it replaces question 7 of the port plan):**
1. **Remove the set number;** 18 bits reserved. My recommendation.
2. **Replace it by an 8-bit correlation class;** 10 bits reserved. Only worth it if a consumer of correlations is
   named.
3. **Keep it as an index of a fixed-depth board table:** 13 bits (8,192 sets) or 14 bits (16,384). This also decides
   the board table now, before the chain measurement.
4. **16 bits numbering every reachable key.** Works today; the next key change breaks it again.

---

## What was traded away in this review

- **The loss numbers between sets are a model calculation,** exact for Gaussian errors and the tables' own model.
  They do not include the effect of a changed χ² on the choice among the 27 combinations. Measurement 1 covers it.
- **Occupancy is of the kept pattern's key, one per track.** The base fits address a somewhat different list
  (10,370 keys on the same files [R]).
- **The sample is tt̄ and H→ττ at one pileup,** 13 role files.
- **The merge is greedy** (most-used first, first fit). A better clustering could remove more sets, perhaps another
  10-20 % [E]; it would not change the verdict.
- **The crossing test for "the centre track cannot exist" is my simplification** of the chain's rule. 83 of the
  1,201 training sets also fail it, so it over-counts by some percent.
- **The pull comparison between training and model-computed sets is not paired:** they hold different tracks.
- **Board numbers are arithmetic on the documents' memory model,** not a placement.

## Files

- Scripts, logs and results: `/Volumes/WDMac/smartpixels_scratch/coef_design_review/` (`review_measure.py`,
  `review_measure2.py`, `results.json`, `results2.json`, `run.log`, `run2.log`; 0.1 MB). Two lane jobs of under
  30 s each.
- Inputs read: `br_gbl_port/export/brgbl_v1/` (`coef_final.root`, the key list, `model.json`,
  `common_constants.json`) and the port line's per-file outputs for the 13 role files. No nano file was opened.
  Truth columns were used only for the pulls and residual widths.
- Nothing existing was modified.
