# BR-GBL Python reference, frozen 2026-11-28: configuration `brgbl_four_surface_integer`

This folder versions the code of the freeze in `/Volumes/WDMac/smartpixels_scratch/br_gbl_freeze_four_surface_integer/`
(its `MANIFEST.json` lists the outputs, the data inputs, the address table with its builder, and the software versions).

- `REFERENCE.sha256` lists the 19 modules a run imports, with paths relative to `~/smartpixels`.
- Files under `scratch_local/` are copies of the working files at the freeze.
- The `ngtagger-train-brgbl/eval_refitq/br_gbl/` modules are versioned in place in this repository, at commit `2052caa`.
- `fixchain.py` here is the frozen one: sha256 `8f2049bf…`. It differs from the reviewed `3500ab32…` only in line 128,
  where `FINAL_FIT_ADDRESS_TABLE` points at the freeze's copy of the address table.
- To check: `cd ~/smartpixels && shasum -a 256 -c ngtagger-train-brgbl/eval_refitq/br_gbl_freeze_four_surface_integer/REFERENCE.sha256`,
  which checks the working files against the freeze.

The design: `doc-archive/br-gbl/ALGORITHM.md` (stage 7, sections 6b-6d). The measurements:
`CLUSTER_FOUR_SURFACE_FIT.md` sections 10-20. The reviews: `FINAL_CANDIDATE_REVIEW.md` sections 12-15. The track MVAs
retrained on it: `MVA_RETRAINING_FOUR_SURFACE.md`. It supersedes the reference in `../br_gbl_port_reference/`
(configuration `port_d2`).
