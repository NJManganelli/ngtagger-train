# RESUME: the AAAA angle × quantization sweep of the BR-GBL chain (2026-11-25 10:26 CST)

- **Plan:** `doc-archive/br-gbl/ANGLE_QUANT_PLAN.md`. **Results:** `doc-archive/br-gbl/ANGLE_QUANT_SCENARIOS.md`.
  Outputs: `/Volumes/WDMac/smartpixels_scratch/direct_regression_bdt/scenarios/`.
- **State:** all 16 AAAA scenarios are done (chain, kept trials, test once, comparison, report) and tracks_BRGBL are
  stored for all 16. Nothing is running.
- **trees_BRGBL are HELD** (coordinator, 09:45: the selection may change).
  - 15 scenarios were trained 08:20-09:30 (`<scenario>/mva_BRGBL/`); not evaluated.
  - The sixteenth (neither, trunc4444) was not started.
  - `run_mva.sh` resumes (each step skipped when done); `smva.py compare` gives the paired table.
  - If the selection changes, retrain on the new tracks instead.
- **To rerun anything:** `scenarios/run_scen.sh <quant> <angle>`. It is idempotent and verifies that outputs load;
  12 scenarios had their rebuildable intermediates removed, and it rebuilds them.
- **AAAI / IAAA:** wait for the coordinator. They need `semul.py` for their nanos (the emulation is per detector
  scenario's clusters) and `run_scen.sh` with the detector in the paths (today AAAA is written in the folder names and
  in `sclus`/`semul` paths).
- **Environment** of every scenario script: `DRB_SPLIT=mixed`, `DRB_QUANT`, `DRB_ANGLE`, `DRB_SCEN_OUT`,
  `DRB_SCEN_TABLES` (see `run_scen.sh`). Jobs go through `gr.sh`, the shared guard.
