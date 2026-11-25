# SmartPixels: answers to the group's follow-up questions (2026-10-28)

Code at v2p6pre1 (CMSSW branch `smartpixels-phase3-tier2refit`, tag `smartpixels-phase3-digirefit-v2p6pre1`; the
CMSSW_17 backport is file-identical in these packages). Tagger results: the slim-tier test run, job
20261026T125234Z-tagger-slimtier-test-11722 (RelValTTbar_14TeV PU200 D121, 8,500 events common to all masks, 1,693
test events). All emulated SmartPixels responses (angles, positions) are placeholders: nothing here is a statement
about the real sensor. Paths below are relative to `L1Trigger/Phase3SmartPixels/` unless noted.

## 1. Seedless refit: are the projections updated with each accepted hit, per branch?

**Yes.** Each branch carries its own five helix parameters and covariance. At every layer, all of these come from
that branch's current state:
- the window centre and width;
- the ranking χ²;
- the two-layer choice;
- the update.

"Current" means every hit the branch has accepted, plus the material noise added since its previous surface
(`src/SmartPixelsRefitV3.cc`: state per copy 528-538, projection 757-804, window from S = J C Jᵀ 276 and 796-808,
update in place 905-909).

- **Branching (default `hitChoice="tree2"`).** When a window opens, it holds three copies:
  - the best cluster applied;
  - the runner-up applied;
  - a skip.

  Each copy projects the next layer from its own updated state. The choice is committed one layer later, at the
  lowest score: first-layer χ² (or the skip price P) plus the best second-layer χ² (capped at P). It is a rolling
  two-layer look-ahead with at most three live copies, not a growing tree (1003-1095).
- **Not refreshed:**
  - The list and order of surfaces is computed once from the OT helix: outside-in, IL4 → IL1, plus the discs the OT
    helix crosses (286-317, 935). So is the barrel/disc flag that picks the material model and the price bins.
  - Within one cluster, the four scalar updates (x, y, cot α, cot β) share one Jacobian: a single extended Kalman
    step, not iterated (853-922).
  - The window uses the prediction covariance only; the cluster error enters only the χ² (805-807).
  - The field is uniform and there is no energy loss: material only inflates the covariance.
  - P is a calibrated constant per bin.
  - There are no fixed-point, lookup-table or precomputed windows in v3.
- **Angles** enter the ranking, the two-layer choice and the update. The predicted angles also key the error
  tables. They are **never a cut on clusters in v3**: the window and gate angle cuts of the Python replay were not
  ported (doc/RefitV3Design.md 62-63).

## 2. Tracking-particle truth per sensor crossing, for a new PixelAV simulation

**Already stored:**
- **The nano cluster table**, for 84 % of IT clusters (those with a TP), carries:
  - the TP index and pT;
  - the production vertex and the η/φ at production;
  - the true local cot α / cot β from the TP helix at the hit;
  - the charge fraction.
- **`L1TTP`** carries pdgId, bunch crossing and event, the kinematics and vertex at production, and the generator links.
- **A study ntuplizer**, `SmartPixelsClusterAdcNtuplizer` (ARM area), already records per cluster:
  - the pixel map (ADC and charge), the module pitch and thickness;
  - B and the Lorentz angles;
  - the dominant TP;
  - the highest-|p| PSimHit: position, cot angles, |p|, time of flight, energy loss, particle and process type.

**Not stored anywhere today:**
- the true entry and exit points, and the momentum at the module;
- the local B and the Lorentz tangents per crossing;
- the depositing particle's own pdgId (1.9 % of TP-linked clusters have a neutral dominant TP);
- crossings that left no cluster.

PSimHits exist only for the signal interaction, about 2 % of clusters at PU200. So a full-truth dump should run on
noPU TTbar plus noPU MinBias, for the soft spectrum that pileup produces.

**Proposed record**, one per (particle, module) crossing, in the module-local frame:

| field | unit |
|---|---|
| detId, surface | – |
| TP index, SimTrack id, event id (event, bx) | – |
| cluster index (−1 if none), charge share | – |
| pdgId and charge of the depositing particle, process type, primary flag | – |
| entry point and exit point (x, y, z) | cm, local |
| momentum vector at entry: gives \|p\|, cot α = px/pz, cot β = py/pz and the direction sense | GeV, local |
| time of flight, energy loss | ns, keV |
| distance from the TP helix to the PSimHit (flags scattering, delta rays, loopers) | cm |
| local B, digitizer Lorentz tangents | T, – |
| module constants, by detId from the geometry JSON | – |

This maps directly onto PixelAV's input:
- the entry point in µm;
- the momentum vector;
- the number of electron–hole pairs, from the energy loss divided by 3.61 eV;
- the frame change `x_pix = −y_cms`, `y_pix = −x_cms`, `z_pix = −z_cms` (doc/PixelAVAngleResponseSpec.md 61-77).

The entry-face convention must be confirmed with the PixelAV author.

**Where it would be produced:** a new crossing-centred EDAnalyzer, next to the ADC ntuplizer, writing a flat tree,
then parquet with PixelAV's column names. The alternative is a nano table in a new add-on flavour, only if crossings
must be joined with the canonical tables (e.g. inefficiency denominators).

**Size**, at about 42 B per crossing compressed, per PU200 event:

| selection | size |
|---|---|
| all TP crossings that leave a cluster (about 56k) | ~2.4 MB |
| TP pT > 0.5 GeV | 0.85 MB |
| TP pT > 1 GeV | 0.26 MB |
| signal interaction only | 0.05 MB |

A sparse pixel map would add about 35 %.

**CMS kinematics to cover**, TP pT > 1 GeV, from 40 local PU200 TTbar events:

| surface | crossings/event | cot α (1–99 %) | \|cot β\| median / 90 % / 99 % | p median [GeV] |
|---|---|---|---|---|
| IL1 | 988 | −0.31 … 0.62 | 1.79 / 5.3 / 8.5 | 3.3 |
| IL2 | 728 | −0.75 … 0.81 | 1.13 / 2.9 / 7.9 | 2.4 |
| IL3 | 540 | −1.41 … 1.44 | 0.78 / 1.8 / 11.8 | 2.0 |
| IL4 | 443 | −1.66 … 1.85 | 0.62 / 1.4 / 16.5 | 1.8 |
| ID1–ID4 | ~960 each | within ±0.17 | 0.14–0.27 / 0.26–0.54 / 0.5–0.94 | 5.6–10.8 |

Particle mix: π 77 %, K 8 %, e 6 %, p 5 %, μ 0.7 %.
- With all pT, 1.5–3.3 % of barrel crossings have |cot β| > 7.2, beyond the current PixelAV network's coverage.
- The discs (no Lorentz drift) are a regime the barrel production does not cover.

**Suggested samples:**
- **Training:** cover the CMS-populated region roughly flat, per sensor type:
  - IL1, which is 3D with no drift;
  - IL2–IL4, planar;
  - the discs.

  Include soft p, K and e.
- **Validation:** replay the dumped CMS crossings exactly. Flag delta rays and loopers, out-of-time particles and
  merged clusters.

## 3. Bit-limited SmartPixels positions against Phase-2 offline

- **Today the emulator uses the offline CPE position as-is**, in float, with no quantisation (the physicist's
  choice of 2026-09-28). So the emulation does carry offline resolution.
- **Geometry:** every IT module is 150 µm thick, with a 25 µm (r-φ, x) × 100 µm (z or radial, y) pitch.
- **The range the bits must cover is not fixed in the docs.** The plausible choices:
  - 1 pitch, if a separate address names the pixel;
  - 4 pitches, the span the PixelAV position network was trained on;
  - 16 pitches, the full 16×16 readout window.

  The study program's ~16 bits per cluster exclude addressing, which points to an offset inside an addressed
  window.
- **Offline resolution measured** as CPE minus TP helix, core σ:

  | region | x | y |
  |---|---|---|
  | IL1 | 3.8 µm | 15.6 µm |
  | IL2–IL4, p ≥ 40 GeV | 4.1–7.3 µm | 15–17 µm |
  | discs | 8.5–12 µm | 22–29 µm |

  The discs are close to binary, since most clusters are 1 pixel wide. IL2–IL4 and the discs are upper bounds,
  because the truth helix has no multiple scattering.

**Resolution ratio to offline**, with quantisation step range/2ⁿ and σ = step/√12 added in quadrature:

| range | 4 bits | 5 bits | 6 bits |
|---|---|---|---|
| 1 pitch | ≤ 1.01 | 1.00 | 1.00 |
| 4 pitches | 1.02–1.11 | ≤ 1.03 | ≤ 1.01 |
| 16 pitches (full window), barrel | 2.0–2.15 | 1.33–1.38 | 1.09–1.11 |
| 16 pitches, discs | 1.3–1.65 | 1.09–1.20 | 1.02–1.05 |

- **Direct quantisation of the measured residuals:** the barrel core comes out 5–15 % worse than the quadrature
  estimate. On the discs, a grid aligned with the pixel boundaries costs less.
- **The loss is largest where offline is best:** barrel z at |cot β| 0.6–1.0 (|η| ≈ 0.6–0.9) loses 3.3× at 16
  pitches / 4 bits.
- **If the real sensor has PixelAV's 12.5 × 50 µm pitch,** the network's position (core 1.45 µm in x, 6.2 µm in y)
  stays at 0.4–0.5 × the Phase-2 offline resolution, even after quantisation. The exception is 16 pitches at 4 bits,
  which is about 1.1×.

**Verdict:** using offline resolution flatters the emulation only if both hold:
1. the sensor keeps the 25 × 100 µm pitch;
2. 4–5 bits must span the whole 16-pixel window: about 2× worse at 4 bits, 1.3–1.4× at 5 bits.

With ranges of 4 pitches or less, or with 6 bits, the loss is at most 10 %.

These numbers come from local files (1,000 + 50 events) while WDMac was detached. They are to be re-measured on
canon_v5 statistics, with PSimHit truth for IL2–IL4 and the discs.

## 4. Seedless-refit variants with only α or only β

- **The fitting engine supports it by configuration alone:**
  `seedlessRefitConfig={"v3": {"angleUse": ["rank:alpha:barrel","rank:alpha:disc","update:alpha:barrel","update:alpha:disc"]}}`
  (or the β equivalent). The gate becomes the exact χ² over the dimensions kept, and the skip prices for the α-only
  and β-only sets already exist.
- **Small code changes are needed before productions** (about 1 day):
  - The nano/tier configuration route rejects v3 settings today. That is about 10 lines; a `--customise_commands`
    stopgap exists.
  - The older `useAngles` switch is silently ignored by v3, so a guard is needed.
  - The file marker should record which angles were used.
  - The track heads and the tagger track MVA have α features only, and no β feature.
    - Their α features check that the cluster *has* α, not that α was applied, so a −999 pull would enter as 999
      in α-off runs.
    - This does not happen in current productions: 0 of 801,509 accepted hits with α in 10 AAAA files.
    - The fix is about 2 lines on each side.
  - The variants can't share one job, so they would be separate productions paired by (run, lumi, event).
- **Calibrations:**
  - The position-error tables, the angle tables and the seed model don't depend on which angles are used, so they
    stay as they are.
  - The disc material scale depends on it only weakly.
  - **The skip prices are the only calibration to re-derive.** The α-only and β-only prices exist, but were measured
    on states that had used both angles.
- **Good enough without recalibrating:**
  - The window, the update and the ranking are unbiased.
  - The two-layer choice is exact at the first layer; at later layers expect a shift of a few percent.
  - The heads and the taggers must be retrained per variant.
  - A degrees-of-freedom rescale of the price is not valid: the prices are far from χ²-shaped.
- **Effort:**
  - **Quick variant:** about 1.5 days hands-on and 2–3 days elapsed. That includes about 8 h of production per
    variant, run one job at a time, then resolution and tagger checks.
  - **Fully recalibrated:** about 5–8 days elapsed, with 1–2 days per angle in the replay. No census rerun is needed.
  - Every change also goes into the CMSSW_17 backport.

## 5. Tagger inputs (per jet: the 16 leading PUPPI candidates of `L1puppiJetSC4NG`)

Updated 2026-10-30: the duplicate input was removed for all new trainings (tagger-slimtier commit aed2706).

| Input set | Per-constituent inputs | Count (slim tier) |
|---|---|---|
| baseline | pt, pt_rel, log pt, Δη, Δφ, mass; type/charge flags (photon, e±, μ±, neutral hadron, charged hadron±); z0, dxy; isfilled; PUPPI weight; hwEmID; hwTkQuality | 20 |
| + track | adds the constituent's track (via `l1TrackIdx`):<br>• the track word: 1/R, tanλ, z0, d0, χ²_rφ, χ²_rz, χ²_bend<br>• the track-quality BDT score<br>• Δz = track z0 − the first `L1Vertex` z0<br>• σ(d0), σ(z0)<br>• the number of accepted IT hits | 32 |
| + track + CMSSW heads | adds the 6 stored heads: P(clean), and log σ̂ of d0, z0, tanλ, 1/R and φ | 38 |
| baseline + heads (new) | baseline plus the 6 heads | 26 |

- **Where the heads come from:** `L1TSmartPixelsExtTrack_head_*` for the SmartPixels masks, and the OT track's
  `L1TExtTrack_head_*` for IIII. A constituent with no track gets 0 for the track inputs and −1 for the heads.
- **Baseline already carries SmartPixels information through the hardware chain.** The PUPPI candidate's z0 and dxy
  come from its track, which in the SmartPixels masks is the refit track.
- **Removed duplicate:** until 2026-10-30, every "+ track" and "+ track + heads" training (canon_v5 study and slim
  tier test run) also had "vtxpv_dxy", an exact copy of the track d0, since L1 has no transverse vertex position.
  Those results are kept as they are. New trainings have 32 / 38 inputs.
- **Status:** retraining "+ track", "+ track + heads" and the new "baseline + heads" for all four masks is prepared
  (about 1¼–1½ h in the heavy lane). It waits for WDMac and the physicist's go.

## 6. Correlated and uncorrelated statistical spread in the efficiency-vs-gen-pT curves

Measured 2026-11-03 on run 2 (TTbar + H→ττ, job 20261103T043835Z-tagger-slimtier-v2-67071), with a paired event
bootstrap of the test events (500 replicates, the same replicate weights for every mask). The 10 % light+gluon
working point is re-derived in every replicate. The breakdown files are in `doc-archive/slimtier-v2-plots/`
(`turnon_stats_<tag>_<input set>_<region>.txt`).

- **Per-bin counting statistics dominate.** With the cut held fixed, the spread equals the binomial error, e.g.
  ±0.019 at ε = 0.77 with 490 jets. This is what the plotted error bars show.
- **The working point's own uncertainty is small**, and it is the only part correlated along a curve.
  - For b on TTbar the cut is known to ±0.004–0.012 in discriminant. It adds 0–0.02 in quadrature per bin, typically
    below 0.01.
  - The mean correlation between different pT bins of one curve is +0.02 to +0.06 for b, and +0.06 to +0.14 for τ.
  - So the points along a curve are essentially independent.
- **Training randomness is not in the error bars, and is sometimes as large as the counting.** The spread of single
  kept trials at their own cut:
  - 0.01–0.05 for the SmartPixels masks, up to 0.10 in the lowest-pT bin;
  - for IIII b at 80–150 GeV, 0.05–0.07, which is larger than the counting error there (0.024–0.027).
  - The deployed 3-trial mean scatters less (about /√3 if the trials were independent).
- **Mask against IIII.** The test events are shared, so the two efficiencies are positively correlated. How much
  depends on how similar the efficiencies are:
  - **b, very different efficiencies.** The correlation is only +0.13 to +0.38, and the paired error of a difference
    is about 10 % smaller than the unpaired one (e.g. 0.028 against 0.032).
    - The jets move one way: at 30–60 GeV, 130–180 b jets pass only in AAAA and 0–4 only in IIII.
  - **τ, similar efficiencies** (both samples). The correlation is +0.5 to +0.65, and the paired error is 30–40 %
    smaller than the unpaired one.
    - Jets move both ways: at 40–60 GeV, 47 pass only in AAAA and 25 only in IIII.
- **Bottom line:**
  - the plotted per-bin binomial bars are right for each curve on its own;
  - for mask-to-mask differences they are slightly conservative for b and 30–40 % conservative for τ;
  - the missing piece is training randomness, which matters most for the OT-only b efficiency at high pT.

## 7. How the train / validation / test split works

- **The split is by event identity.** A fixed 64-bit hash of (run, lumi, event) puts 20 % of events in test; a
  second hash puts 10 % of the rest in validation.
  - It is identical for every mask, every input set, every trial and every rerun, and it does not change as files
    arrive.
  - Only events present in all four masks are used.
  - The jets per event differ slightly by mask, because the L1 jets are rebuilt for each mask.
- **All trials of a cell use exactly the same training, validation and test jets.**
  - They differ only by seed: the initial weights and the shuffle order of the training jets.
  - The training data are not bootstrapped.
  - The validation jets drive early stopping, the failed/outlier screen and the choice of the 3 deployed trials
    (lowest validation loss).
  - The deployed tagger is the mean of the 3 trials' outputs.
- **Bootstrapping happens only at evaluation.** Test events are resampled with the same replicate weights for every
  cell, so comparisons are paired. Differences also include the spread between trials.
- **The 800-event data-volume check** used the same test set. Its training subset was the 800 training events with
  the smallest hash, the same events for both masks.
- **The canon_v5 study used a different split:** a seeded draw by event identity, with its TTbar test events taken
  from files 3–10 only. So its test events differ from the slim tier's.
