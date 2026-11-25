# Physics code review, round 2: the extended collection, the heads converter and the extended scan

Reviewer: physics (CMSSW / L1T), 2026-11-11. Review only.

What was read:
- `git diff 1f2287b..9ddf8c9 -- eval_refitq tests`: common.py, arms.py, heads.py, ext_scan.py, validate_heads.py,
  first_check.py;
- PLAN.md sections 7 and 7b, RESUME.md and ext/SCHEMA_ext.md;
- the checks `heads_converter_validation.json` and `first_check_extended_*`.

What was run: read-only statistics on the prompt-scan units of file 5 and on the first extended unit (IAAA f05). Peak
memory was 90 MB.

## Verdict: APPROVE-WITH-CHANGES

**Nothing found invalidates the running extended scan; do not stop it.** There is no HIGH finding. Both MEDIUM findings
concern the next step (the 7b fit) and its scope, and both can be met from what the scan already stores, or by adding
units.

## MEDIUM

**1. Fit the 7b precision part on the forced refit of every track, not on the "same clusters" tracks.**

Evidence (prompt scan, file 5, `network_float` against `implemented_now`):
- Accepted clusters change for 19.4 % of tracks in IAAA and 28.8 % in AAAA. The first extended unit gives 19.1 % (matched
  tracks with pT ≥ 2 GeV).
- Of the changed visit slots that hold a hit in both arms, 88 % (IAAA) and 90 % (AAAA) swap one crossing cluster of the
  particle for another. 91-93 % of those slots lie on surfaces with two crossing clusters, i.e. the particle crosses two
  overlapping modules. v3 takes one hit per surface, so the choice between the two flips with any small change of errors
  or angles.
- These swaps are precision-neutral. Correct-hit counts change on only 15 % of the changed tracks.

The problem:
- With `same_clusters` (ext_scan.py:129) as the switch between the precision part and the hit-choice part (PLAN 7b,
  "tracks keeping their clusters"), a fifth to a quarter of tracks go to the donor model for an overlap swap.
- The precision tables are then fitted on a sample that excludes overlap tracks.

Change:
- Precision part = forced − today, for every track that today refits. `forced_a` and `forced_cov_diag` are stored.
- Hit-choice part = free − forced, donor-drawn with the measured per-cell probability that free ≠ forced.
- This is the PLAN's own forced-refit decomposition, it needs no rerun, and it handles overlap swaps consistently.

Invalidates: nothing in the scan; it changes the 7b fit design.

**2. The extended scan ships fewer allocations than PLAN 7b lists.**

Evidence:
- PLAN 7b: "Only allocations that were run directly are shipped: the fixed points, the eleven 16-bit allocations, the
  bending-angle-only family and the one-at-a-time scan points."
- `ext_scan.SHIPPED` (ext_scan.py:39-41) and PREREG_ext.txt have 30 arms. Missing:
  - two fixed points: `bending_float`, `alloc_6604_wholesensor`;
  - the bending-angle-only family (`bending_beta_{2,3,5,6,7}b`, `bending_xy_{4,5,7,8}b`);
  - the angle down-scans (`down_alpha_*`, `down_beta_*`);
  - every up-scan.
- The hit-choice part is not additive, so these cannot be interpolated later.

Change, either of two:
- get the physicist's word for the narrower list and state it in PLAN 7b and the README;
- add them as further units (additive, about 50 arms, roughly 1.5× the current extended scan).

Invalidates: nothing.

## LOW

- **The 21-23 % observation is plausible, not a bug.** It is the share of tracks that change clusters. The "~0.5 %" was
  the effect on widths. Measured split of the change share on the prompt file-5 population:

  | cause | IAAA | AAAA |
  |---|---|---|
  | new angle table alone (`implemented_now_newtable`) | 10.4 % | 14.5 % |
  | size-blind position error alone | 1.5 % | 3.8 % |
  | the cap (`network_float` vs `network_float_allsent`) | 0.2 % | 2.0 % |
  | `network_float` in total | 19.4 % | 28.8 % |

  Unmatched extended tracks change at a similar rate (20 % at IAAA). d0 68 % widths of prompt tracks move by +0.4 % on the
  unchanged tracks and +1.5 % on the changed ones (IAAA).
- **Extended wiring verified.**
  - `common.file_branch` maps only L1TTrack, L1TTrackStub, L1TSmartPixelsTrack and L1TSmartPixelsRefitHit. The cluster,
    TP and OT-stub tables are shared.
  - `producer_config` reads the extended producer (otNPar 5, so the d0 floor acts only on a missing variance).
  - The extended first check passes (99.99 % of crossings agree; state ≤ 1.3e-3 σ with float positions). That is
    end-to-end evidence that nothing on the refit path reads a prompt table.
  - One fragile point: `heads.FAMILY = "canonical"` reads the extended tables only through `COLLECTION`. ext_scan.py:61
    asserts it; add the same assert inside `heads.stored_columns` / `refuse_truth`.
- **Seed model and payload.** The replay reproduces CMSSW's extended v3 refit on the same payload, so the target is
  right. The prompt-fitted seed model's known limitation for particles born beyond IL1 (RefitV3Design.md "Known
  limitations") is common to every arm. Add it to 7b's "cannot carry" list.
- **Converter, the three computed inputs.** They follow the producer (L1SmartPixelsTrackProducer.cc:1764-1799 and
  2586-2645):
  - spixChi2ITAtRefit: same module only, the applied errors (`rec["sigpos"]`, arms.py `_apply`);
  - spixShiftChi2 and spixLogDetRatio: C_OT after the weak d0 prior, −999 rules as the producer's.

  Validated on "implemented now" (median relative difference ≤ 9e-4; spixChi2ITAtRefit is the worst, from input
  rounding). Verified.
- **Converter, "not sent / flagged = no angle"** (heads.py:179-187). hasAlpha, chi2IncAlpha and pullAlpha are consistent
  with trackmva's hasAlpha convention, so no 999 pulls arise. It is unvalidated by construction (no reference exists);
  accepted.
- **Truth guard.** `refuse_truth_inputs` screens every nano branch behind the 38 inputs, with the extended titles through
  `file_branch`. The replay-built inputs read only consumer-side columns. The blanking check proved that on the prompt
  collection; repeat it once on the extended collection (10 events).
- **Per-arm covariance.** Only the diagonal is stored (the full matrix for "implemented now" only), so the
  parametrization keeps today's correlations. No tagger or head input reads a refit correlation; state it in 7b's
  "cannot carry".
- **Per-slot clusters.** The extended units store none, so overlap swaps cannot be separated afterwards. That is not
  needed with MEDIUM 1.

## Not verified

- No arm was run, and I did not repeat the extended first check or the converter validation.
- The rest of the extended scan's outputs had not arrived yet; one of 60 units was read.
