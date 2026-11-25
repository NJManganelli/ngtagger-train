# tracks_BRGBL per (angle scenario, quantization scenario), AAAA: what exists and how to read it

For the track-MVA agent (`track_mva_shared_network/BRGBL_MVA_PLAN.md`, section 8). Written by the angle × quantization
sweep (`doc-archive/br-gbl/ANGLE_QUANT_PLAN.md`); nothing in the track-MVA folder was modified.

## Where

- One folder per scenario: `/Volumes/WDMac/smartpixels_scratch/direct_regression_bdt/scenarios/BRGBL_AAAA_<angle>_<quant>/`.
  - `<angle>`: `both-angles`, `bending-only`, `non-bending-only`, `neither`;
  - `<quant>`: `notruncfloat`, `truncfloat`, `trunc4744`, `trunc4444`.
- The kept trial of each ranker size is named in `eval/spick_d3.json` and `eval/spick_d4.json` (`kept_ranker`, e.g.
  `rkmx_outs2_d3_n50c` = 50 trees × depth 3, seed 2).
- **tracks_BRGBL in your format:** `tracks_BRGBL/<kept ranker>/<sample>_f<NN>.npz` + `meta_all.json` +
  `model_constants.npz`, every role file, recommended selection (50 trees × depth 3; outer top, inner top, second or skip (9 combinations), price 100).
  - They were made by your `brgbl_chain.py` (`build` + `one_file`, imported unchanged) run on the scenario's folders
    (`scenarios/stracks.py`).
  - The checks are in `meta_all.json`: choice arrays against the scenario's stored choices; the kept estimate against
    its stored 9 combinations.
- The chain's own files mirror the study's layout:
  - `eval/sel_*`, `eval/step1_<R>_g_*`, `eval/pcond_choice_<R>_g_slots8-4-8-4_<set>.npz`, `eval/scomb_<R>_<val|test>.npz`
    (the 9 combinations, the keys of `pcond_combos`);
  - `tables/cand_*`, `tables/cand2_<R>_g_*`, `models/step2_<R>_g_slots8-4-8-4_*.ubj`;
  - per-file track tables in `../tables_AAAA_<quant>_cap-<none|pt|random>/`.

## To run your code on a scenario yourself

Put `scratch_local/direct_regression_bdt/scenarios/` FIRST on `sys.path`, before the study folder, so that `drb`,
`partb`, `rank` and `build_table` are the scenario copies. Then set:

    DRB_SPLIT=mixed DRB_QUANT=<quant> DRB_ANGLE=<angle>
    DRB_SCEN_OUT=<the scenario folder> DRB_SCEN_TABLES=<its tables_AAAA_... folder>

The cap kind is `none` for notruncfloat, `pt` with the bending angle, `random` without it. `scenarios/stracks.py`
shows the import order.

## The angle inputs per scenario (for your `--angles` variant)

- Your `dφ` (cluster direction azimuth − fitted direction) is the **bending-plane** input; your `dcotθ` the
  **non-bending** one.
- In the scenarios without an angle, the removed input is NaN in the candidates. So map:

| angle scenario | keep |
|---|---|
| both-angles | dφ and dcotθ (alpha_beta) |
| bending-only | dφ only |
| non-bending-only | dcotθ only |
| neither | none |

Note the naming clash: in SmartPixels terms the bending angle is "β" (CMS local cot α). Your table calls `dφ`
"α-like". The physics mapping above is what counts.
