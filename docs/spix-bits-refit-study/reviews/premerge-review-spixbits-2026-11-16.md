# Pre-merge review of branch `spixbits` (ngtagger-train)

Reviewer: code review before the merge into `main` and the push to GitHub, 2026-11-16 / 17. Review only: nothing was
edited, committed, checked out, stashed, fetched or pushed, and nothing was written into either worktree. Scratch
files went to the session's scratch folder only.

## Verdict: merge as is

There is no HIGH finding. Nothing found is a correctness mistake in the quantizer, the cap of three per sub-area, the
replay refit path, or the shared library defaults. Seven MEDIUM findings follow; three of them (1, 2, 3) concern what
the write-ups and a slide deck may say about the code, and are worth settling before the deck quotes it. None needs
to block the merge.

Choices made in this review that you may want to weigh:
- I rated the truth-anchored parametrization (MEDIUM 1) as MEDIUM, not HIGH, because statistics review 2 specified
  it. If the deck is to say "no truth reaches the tagger's inputs", treat it as HIGH for the deck.
- Two of my checks went over the 1.5 GB guideline (listed under "What was run").
- The track-MVA and tagger training code (architecture, loss) is not in this diff and was not reviewed line by line.

## What was reviewed

- Tip: `spixbits` = `5c5e04ed339c2eb1e08740246b3063be1911f8de`, 73 commits ahead of `main`. The review was
  interrupted once. At the resume `git rev-parse spixbits` gave the same commit and the worktree had no uncommitted
  change, so I saw no new commits, although I was told the branch had moved.
- `main` = `47d265a0dcda024084e165ccbdec8791fb8ba1ca`; `origin/main` = `8dd63c2d832c45a8f18eecae586a1ab8f4f69097`
  (the local reference; not fetched).
- `git diff main...spixbits`: 78 files, +14,453 / −58 lines.
- Read in full: `emulate.py`, `registry.py`, `run_scan.py` (to line 400), `spixbits_apply.py`, `quant_shift.py`,
  `displacement.py`, `study.py`, the diffs of `replay/arms.py`, `replay/common.py`, `combinatorics/ot_projection.py`,
  `src/ngtagger/data/nano.py`, `features.py`, `tagger_sp/common.py`, `build.py`, `slimtier.py`, `trial_select.py`,
  `run_all.sh`, the drivers `first_pass.sh` and `scan_1d.sh`, `tests/test_spixbits.py` (to line 200), PLAN.md
  sections 2 to 5, code reviews 2 and 3.
- Read in part or only searched: `retrain_heads_q.py`, `retrain_heads.py`, `ext_scan.py`, `pair_finder.py`,
  `displacement_heads*.py`, `param_*.py`, `analysis/*`, `analyze.py`, `postscan.py`, the PREREG texts.

## What was run

All from a scratch directory with the repository's environment, `PYTHONDONTWRITEBYTECODE=1`, no pytest cache.

| check | result | peak memory |
|---|---|---|
| `tests/test_spixbits.py` | 19 passed, 0 skipped | small |
| `test_trackmva.py` | 18 passed | 0.3 GB |
| `test_refit_replay.py` | 17 passed, 2 skipped (need `NGTAGGER_TEST_NANO`) | 0.3 GB |
| `test_replay_kat.py` | **all 30 skipped** ("file 4 not mounted": the default input is canon_v4) | — |
| `test_smoke.py` | 3 passed, 2 skipped (need `NGTAGGER_TEST_NANO`) | **3.9 GB** |
| `test_charge.py` | 8 passed, 1 skipped (same reason) | **3.8 GB** |
| `test_spops.py`, `test_omnibus_discs.py`, `test_vtxdxy.py`, `test_sc8_pipeline.py` | 8, 10, 21, 5 passed | ≤ 0.7 GB |
| replay default: `arms.v3` on 4 events of canon_v5 AAAA file 4 (789 tracks), main's tree against the branch's | all 19 common outputs bit-identical; the branch adds 5 diagnostic arrays | 0.7 GB |
| cap, quantizers, refit: `run_scan.run_unit` and `emulate` on 10 events of AAAA file 4 (732,950 clusters) | see finding texts | **1.7 GB** |
| angle quantizer on random ranges and edge values | see LOW 1 | small |

WDMac and the SD card were mounted. No test in the files above read them except my own two replay checks (WDMac).
`test_smoke.py` and `test_charge.py` exceeded the 1.5 GB guideline (about 35 s each); the 10-event check exceeded it
slightly. Those are over the limit you set; I did not know their size before running them.

## Answers to the points of item 1 (the code a deck will quote)

- **Position quantizer** (`emulate.py:113-116`). q = x0 + (floor((x − x0)/step − φ) + φ + ½)·step, as PLAN 4a.
  Verified on data: |q − x| ≤ step/2 exactly (75.000 µm at 150 µm, 18.750 µm at 37.5 µm), RMS = step/√12 to 0.02 %.
  Step = 2400 µm / 2^bits (`registry.py:22-24`). No saturation and no clamp to the sub-area (MEDIUM 3).
- **Units and frames.** Steps in µm × 1e-4 → cm (`emulate.py:374`). SmartPixels x step → `localY`, y step →
  `localX` (`emulate.py:371-372`, `run_scan.py:107`). SmartPixels α → `localCotBeta`, β (bending) → `localCotAlpha`
  (`emulate.py:398`); `build_arm` switches the engine's "alpha" for a sent β (`run_scan.py:101`). All consistent
  with PLAN section 2; the unit test `test_build_arm_frames_and_defaults` covers the arm side.
- **Angle quantizer** (`emulate.py:119-126`). 2^N − 2 value codes over [lo, hi), decoded at the code's centre;
  underflow below lo, overflow at or above hi, decoded at the range edge. Verified on data at 4 bits: at most 16
  distinct decoded values per link (14 centres + 2 edges); 2.8 % of all clusters flagged in α and 5.9 % in β (the
  ranges are fitted on the central 99.5 % of clusters of charged particles with pT ≥ 2 GeV, so the share over all
  clusters is larger). Mean of decoded − input: −0.0002 (α), −0.00004 (β).
- **Unquantized option.** `bits_alpha` / `bits_beta` = None and `step_*_um` = None leave the value untouched;
  verified bit-equal on data for the float scenarios.
- **Per-link ranges.** A pool's range is mapped into the link's frame with the pool sign (`emulate.py:392-393`).
  The link tables file has 102 pools for 144 links; the largest range edge is |cot| 10.07, inside the measured-angle
  cap of 12, so a flag code's decoded edge never loses its has-angle flag.
- **Sub-area.** index = floor((local + module half-size) / 2.4 mm), clipped to 0..63, counted from the module edge
  (`emulate.py:292`). See MEDIUM 2.
- **Cap and pT ranking** (`emulate.py:298-311, 341-344`). Per (event, module, sub-area) the three clusters of highest
  pT from the unquantized network bending angle are sent; ties by the cluster's hash; no bending angle = pT 0 = last.
  Verified against an independent grouping on 588,149 occupied sub-areas: every one sends min(count, 3); every unsent
  cluster has pT at or below the lowest sent one of its sub-area; `n_in_subarea` agrees. 5,816 sub-areas held more
  than three clusters and 7,776 clusters were not sent (the same number for the random control, as it must be).
- **Keep-at-least-one rule: there is none**, in the code or in PLAN.md, README_ptcap.md or results/ptcap. A
  sub-area with any cluster always sends at least one because the cap is three. If the deck means to state such a
  rule, it has no counterpart in the code.
- **A track whose cluster is dropped.** The unsent cluster's key is set to −1, so no window can find it
  (`emulate.py:406-410`; the window joins on (event, detId) in `ot_projection.py:731-733`). The track is refit with
  whatever else its windows hold: another cluster, or no hit on that surface. Verified on 10 events: in 4/4/4/4 and
  6/6/0/4 no accepted hit is an unsent cluster (0 of 6,726 and 6,642 accepted hits), while the "all sent" control
  accepts 27 of the 32 crossing clusters the cap would have dropped. One track of 1,715 lost its refit in 4/4/4/4.
  The **forced** refit is different: see MEDIUM 4.

## MEDIUM

**1. In a quantization-scenario tagger run, some tagger inputs are built from truth; the truth guard cannot see it,
and the docstring reads as if none were.**
- Where: `tagger_sp/quant_shift.py:31-32, 251-252, 278-290`; `spixbits/spixbits_apply.py:208-213, 254-257`.
- What: `TrackOverride.columns` reads the OT track's particle (`<OT table>_tp_pt, tanL, phi0, z0, d0, charge`) and
  passes it to `spixbits_apply.apply`. There, for a track in the "changed" (hit-choice) state that has a particle,
  the new parameters are `truth + sigma_today × donor residual` (line 256). The probability of that state also
  depends on truth (`matched`, `pull`, lines 208-213). The outputs `rInv, tanL, z0, d0`, the two covariances and,
  with re-encoded candidates, the candidate's dxy and z0 go to the tagger.
- This is the design statistics review 2 specified (its section "3. Changed"), so it is not a mistake. But
  `refuse_truth_inputs` screens only the head-input branches by title; it does not, and cannot, see this path.
- Why it matters: the sentence "no truth column becomes a tagger input" (quant_shift.py:31-32) is true only in the
  narrow sense that no truth column is copied. A deck that quotes it would state more than the code does. A tagger
  can in principle learn from the difference in treatment between tracks with and without a particle.
- Suggested fix: reword the docstring to say which inputs are truth-anchored and for which share of tracks; quote
  that share (the "changed" fraction) beside every tagger number of a quantization scenario. No code change needed.
- Verified by reading only.

**2. The 2.4 mm sub-areas are counted from the module edge, and the larger modules are not a whole number of them.**
- Where: `spixbits/emulate.py:290-293`.
- What, verified on the geometry and on data: the modules are 16.8 × 21.6 mm (7 × 9 sub-areas, exact) or
  33.85 × 43.45 mm (14.104 × 18.104 sub-areas). On the larger modules the grid drifts off the sensor boundaries
  after the gap between sensors, and a 15th / 19th sub-area 0.25 mm wide exists at the far edge. Clusters whose
  position lies beyond the module's edge (33 of 732,950) are clipped into the edge sub-area.
- Why it matters: PLAN.md says the 2.4 mm grid "is locked to the pixel grid" and describes the modules as "a mosaic
  of such sensors". The code does not tile per sensor. The effect on the cap is small (a boundary displaced by
  0.25 mm on part of the larger modules) but the sub-area definition is one of the things the deck quotes.
- Suggested fix: state the definition in the docstring and PLAN 4c as it is; or tile per sensor if the geometry
  file can give the sensor boundaries. I did not measure how the cap's losses change.

**3. "N bits" for a position is a step size with a per-cluster grid phase, not an N-bit code.**
- Where: `spixbits/emulate.py:113-116`; `spixbits/registry.py:4-6, 22-24`.
- What, verified on data: with the random phase the grid has 2^N + 1 cells across a sub-area (code index −1..15 at
  4 bits; −2 for the clipped clusters of MEDIUM 2). At 4 bits 1.6 % of decoded positions lie outside the cluster's
  own sub-area and 0.19 % (r-φ) / 0.08 % (z) outside the module; at 6 bits 0.4-0.5 % and 0.03 %.
- The function's docstring and PLAN 4a give the formula, so the code does what they say. The registry and the
  result tables say "bits per output over the 2.4 mm sub-area", which a reader takes as an exact code.
- Suggested fix: one sentence wherever bits are quoted: "N bits = a step of 2.4 mm / 2^N; the emulation gives each
  cluster its own grid phase, so the error is uniform within ± step/2".

**4. The forced refit uses clusters the cap did not send.**
- Where: `spixbits/run_scan.py:360`; `replay/arms.py:1120-1129` (`refit_forced` takes the cluster by index and
  never consults the window key).
- What: for a capped quantization scenario the "precision" part (forced − today) is computed with today's
  clusters, including any the cap removed; the cap acts only in the free refit, so its whole effect sits in the
  "hit choice" part. Verified: `forced_refit` is true for every track in 4/4/4/4.
- This is consistent with the decomposition (code review 2, MEDIUM 1) but I did not find it stated in PLAN.md.
- Suggested fix: one line in PLAN section 6 / 7b and in the README's decomposition table.

**5. The event split of the per-scenario heads joins on (run, lumi, event) with no check of the tier.**
- Where: `spixbits/retrain_heads_q.py:89-107, 141-147`; the same pattern in `displacement_heads_q.py:64-79` and
  `pair_finder.py:67-83`.
- What: the scan's tracks (study tier) are joined to the tagger study's split through `tagger_sp/common`, whose
  tier comes from `TAGGER_SP_TIER`. The scripts set a default output folder but never require
  `C.TIER == "canonical"`. The tagger drivers export `TAGGER_SP_TIER=slim`. The two tiers carry the same identity
  numbers for different physics events, so the assert "a scan event is missing from the tagger study's split"
  would not catch a wrong tier.
- I found no sign that this has happened, and I did not check whether a slim-tier `tracks` cache exists that such a
  run could read (without one it would fail loudly).
- Suggested fix: `assert C.TIER == "canonical"` at the top of `split()` and of the two other loaders.

**6. The link ranges and angle-error tables are fitted on all ten files, including files 4 and 6.**
- Where: `spixbits/fit_links.py:39` (`files=ST.ALL_FILES`), `spixbits/study.py:39`; `postscan.py:74` also reads all
  ten for the direct network-position point.
- What: PLAN 4b says so openly ("fitted in-sample on all ten files"), and the scan files 5, 7, 8, 9, 10 are in the
  fit as well. The heads' trainings do leave files 4 and 6 out (`retrain_heads.py:47`, `displacement_heads.py:321`,
  `pair_finder.py:87`).
- Why listed: it is the one place where the protected files enter a fit. If that was accepted when the plan was
  approved, nothing is to be done; I could not tell from the reviews I read.

**7. Tests: the crucial new behaviour is mostly untested, and the replay's regression tests do not run.**
- No test covers: the cap (`keep_three`, both rankings), `emulate()` as a whole (frames of the written columns,
  the −1 key), `load_jets(track_override=...)` (neither that the default is unchanged nor that an override lands on
  the right tracks), `quant_shift.z0_code` / `dxy_code`, `displacement.crossings` / `radius_range`,
  `spixbits_apply.apply` on its "changed" path.
- `test_replay_kat.py` skips all 30 tests because its default input (canon_v4) is gone. So nothing in the suite
  checks that the changes to `replay/arms.py` and `ot_projection.py` leave v3 unchanged. I checked it by hand on
  4 events (bit-identical); a test pointed at canon_v5 would keep it checked.
- Suggested fix: a synthetic test of `keep_three` (it needs to be lifted out of `base()`), one of `emulate()` on a
  hand-built context, and one of `load_jets` default against `track_override` with no fields.

## LOW

1. **Angle quantizer, top edge** (`emulate.py:125`). For the largest float below `hi`, `floor((v − lo)/step)` can
   round to n and the value decodes half a step beyond the range (44 % of such constructed values in my test). For a
   real angle the chance is of order 1e-15. `np.minimum(..., n − 1)` removes it. With `nbits = 1` the step is
   infinite and the function returns inf without an error; the registry never asks for 1 bit.
2. **`box_candidates` would give wrong candidates under the cap** (`replay/arms.py:608-610`). It rebuilds the
   cluster key but sorts with `ctx["ko"]`, which `emulate()` replaces with the order of the modified key. v3 uses
   the ellipse window, so no result is affected; a box-window arm combined with a cap would be silently wrong.
   Fix: sort by `ctx["kkey"]`, or raise if the context's key was modified.
3. **A cluster on an unknown module shares module 0's sub-areas** (`emulate.py:289, 298, 310`): it is always sent
   but takes a rank there. None exists in the data I read (0 of 732,950).
4. **Module count constant 8192** in two keys (`emulate.py:298`, `run_scan.py:177`); the geometry has 1,728
   SmartPixels modules. An assert would make it safe.
5. **`nano.py:253-258`**: the `pass` branch. An override that supplies `head_clean` but not all six heads, on a file
   that stores heads, skips reading the stored ones and fails later with a missing-field error. Simplify to one
   condition on "all six supplied".
6. **Replay outputs gain five arrays in every run** (`arms.py:358-367`: `rankchi2`, `sigpos`, `watch_in`,
   `watch_chi2`, `ncand_c`). Values of the existing outputs are unchanged (verified); code on other branches that
   iterates over `out["rec"]` sees new keys.
7. **`displacement.refuse_truth_columns`** tests for "TRUTH" in the title, not `trackmva.TRUTH_MARK`. Broader, so
   safe; use the one constant.
8. **`scan_1d.sh` is committed without the execute bit** (100644); its header shows it started directly.
9. **Unused imports**: `analysis/fixed_points.py:10` (numpy), `checks.py:35` (fom), `first_check.py:23` (OP),
   `heads.py:26` (awkward), `heads_q_eval.py:197` (study), `sanity.py:9` (Path).
10. **Word "row"** for an entry of the network table (`emulate.py:148`, "Row of a network cluster"); docstring only.

## Item 2: shared library code

- `src/ngtagger/data/nano.py`: every new statement is behind `track_override is not None` or a displacement feature
  group; with the default the executed statements are the old ones (read; not run on data, since no jet nano is
  configured for the tests). `features.py`: four new feature groups and one more name prefix; existing groups
  unchanged.
- `eval_refitq/replay/arms.py`, `common.py`, `combinatorics/ot_projection.py` (used by the other branches): new
  switches all default to today's behaviour. Verified bit-identical on 4 events (above). `common.iterate` and
  `producer_config` are unchanged for the prompt collection.
- `tagger_sp/common.py`: `TAGGER_SP_COLLECTION` defaults to "extended", with the old tables; `GROUPS_ALL`, `OUT` and
  `HEAD_GROUP` are unchanged at the defaults (read).
- `tagger_sp/trial_select.py`: the menu target is now taken only where stock scores exist (`AZ.HAS_STOCK`). On the
  extended chain that is the old behaviour provided `HAS_STOCK` is true there; I did not run it.
- `tagger_sp/run_all.sh`: `TAGGER_VARIANTS` defaults to the old three.
- Nothing found that changes behaviour for tagger-slimtier, parallelseed, jet-charge-slimtier, p03disc or
  cmssw17-statcompare beyond LOW 6. I did not try merging those branches.

## Item 3: truth, train / test, tiers

- Truth guard: called before every head-input read (`build.py:72, 239`, `heads.py:151`, `ext_scan.py:151`); the
  displacement inputs have their own (`displacement.py:105`). The one path it does not cover is MEDIUM 1.
- `emulate.blank_unsent_information` exists and the base cluster columns an arm reads are consumer-side. The cap's
  ranking uses the network draw, which is built from the true angle by design (PLAN 4b).
- Train / test: heads are trained on study-tier files and applied to slim-tier events in the tagger runs, so the
  tagger's test events are independent of the heads' training. Files 4 and 6: MEDIUM 6.
- Tiers: `quant_shift` uses (run, lumi, event, track) only to seed its draws, which is not a join.
  `slim_identity.py` compares distributions. The joins by identity are all inside the study tier, subject to
  MEDIUM 5.

## Item 5: hygiene

- **Commit messages.** All 73 commits of `main..spixbits` end with `Assisted-by: Claude Fable 5.2`; none contains
  `Co-Authored-By` or `Signed-off-by`. The 3 commits of `origin/main..main` (56eea4a, 386ecdf, 47d265a) end with
  `Assisted-by: Claude Opus 5.5 (1M context)`; same. **No violation.** One author and committer throughout.
- **Large files.** None over 1 MB in the diff; none over 100 kB. `arms.json` (2,909 lines) equals
  `registry.build()` exactly (checked), so it is a generated file kept on purpose as the frozen registry.
- **Credentials, tokens, e-mail addresses:** none in the added lines.
- **Personal details.** The login name appears in two added lines: `spixbits/fit_links.py:229`
  (`/Users/nmangane/smartpixels/doc-archive/spix-output-bits/quant_bits.json`, a hard-coded input) and
  `spixbits/sizeblind_R_v3.json:3` (the "sample" path). The SD card's volume name `NJM256GBSD` appears in
  `cache_inputs.py:18`, `slim_identity.py:24`, `first_pass.sh:16`, `scan_1d.sh:23`. `origin/main` already has
  `/Users/nmangane` in 162 files and that volume name, so nothing new is disclosed.
- **Machine-specific paths in library code (`src/`):** none.
- **Machine-specific defaults in study scripts** (documented in their docstrings; several have an environment
  override): `/Volumes/WDMac/smartpixels_scratch/...` (study.py `CANON_V5`, run_scan.py `MOUNT`, tagger_sp/common.py
  `_DEFAULT_OUT`, ext_scan.py, retrain_heads*.py, displacement_*.py, pair_finder.py, the three shell drivers);
  `~/smartpixels/scratch_local/spixbits` (study.py, override `SPIXBITS_OUT`; heads and displacement outputs);
  `~/smartpixels/doc-archive/spix-bits-refit-study/...` (quant_shift.py `PARAM_DIR`, override `TAGGER_SP_PARAM_DIR`;
  analysis/*.py; scan_1d_table.py; param_export.py); `$HOME/smartpixels/ngtagger-train` and its pixi python and
  `ops/spheavy` (first_pass.sh, scan_1d.sh, run_prompt_quant.sh). The shell drivers cannot run elsewhere unedited.
- **Debug code, TODO / FIXME:** none. **Dead code:** the unused imports of LOW 9 and the `pass` of LOW 5.
- **Planted-defect switches** (`Links.flip_facing`, `code_angles_override`, `errors_not_following`,
  `LinkLookup.scale`, `defect=` in `base`) are deliberate, labelled, and off by default.

## Item 6: merge mechanics

- `git merge-tree --write-tree main spixbits` exits 0 with no conflict. The merge base is `main` itself, so the
  merge is a fast-forward.
- No file the branch adds exists as an untracked or ignored file in the main worktree (its untracked files are
  `angle_closure/`, lookup tables and logs under `eval_refitq/combinatorics/`).
- The main worktree has no modified tracked file.

## Item 7: text that states more than the code, and the word "arm"

- States more than the code: MEDIUM 1 (quant_shift docstring), MEDIUM 2 (PLAN on the grid), MEDIUM 3 ("bits").
  No README or markdown file is added to the tree by this branch; the PREREG texts are the only prose files.
- "arm" for a quantization scenario, user-facing (not asking for a rename):
  - log lines: `run_scan.py:384, 532`, `ext_scan.py:303, 368`, `analysis/core.py:411, 453, 464, 477`;
  - command-line options and help: `--arms` in `run_scan.py` and `ext_scan.py`; `ext_scan.py:384` help ("30 arms");
  - text written into result files: `registry.py:139` ("arm registry ..."), `postscan.py:264` ("the 4/4/4/4
    sub-area arm ..."), `d0sign.py:24`, `sanity.py:39-43` (problem lines);
  - pre-registration texts: `PREREG.txt:4, 11`, `PREREG_ext.txt:5`, `PREREG_param.txt:2, 9, 10, 12`,
    `PREREG_postscan.txt:5, 9, 10`;
  - docstrings throughout `emulate.py`, `run_scan.py`, `ext_scan.py`, `analysis/*.py`.
- Identifiers only (legacy, fine): `arms.json`, `arms.py`, `Arm`, `build_arm`, `ARMS_PER_UNIT`, the `"arms"` keys
  of the registry and of the unit files, `<name>__<column>` array names.
- The markdown the analysis writes uses the plain names (`lib.PLAIN`, `scans.plain`); I found no "arm" in the
  tables it produces.

## What I could not check

- The track-MVA inputs and loss targets and the tagger architecture and loss (`src/ngtagger/train/*`,
  `tagger_sp/train.py`, `joint_heads.py`) are not changed by this branch (one line in `joint_heads.py`); I read
  `joint_heads.targets` and the truth guard only.
- `load_jets` with the default against `main` on a real file (no jet nano configured); the tagger chain end to end.
- `param_model.py`, `param_closure*.py`, `param_export.py`, `displacement_heads*.py`, `pair_finder.py`,
  `analysis/*` and `analyze.py` were searched, not read line by line.
- Whether the result files in `results/ptcap/` were produced by this tip.
- The effect of MEDIUM 2 on the cap's losses, and the share of tracks in the truth-anchored state of MEDIUM 1.
- The other branches were not test-merged with the new `main`.
- `origin/main` is the local reference; GitHub may have moved.
