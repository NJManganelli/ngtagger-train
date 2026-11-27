# BR-GBL port: Python reference snapshot

The Python reference for the CMSSW port of BR-GBL v1 (package 1, 2026-11-26): the final line plus the hardware read
widths. `REFERENCE.sha256` lists every module the reference imports, with paths relative to `~/smartpixels`. Files
under `scratch_local/` are copies of the working files; the `ngtagger-train-brgbl/eval_refitq/br_gbl/` modules are
versioned in place in this repository. Check with `cd ~/smartpixels && shasum -a 256 -c <this folder>/REFERENCE.sha256`.
Plan: `doc-archive/br-gbl/CMSSW_PORT_PLAN.md`; log: `doc-archive/br-gbl/PORT_LOG.md`.
