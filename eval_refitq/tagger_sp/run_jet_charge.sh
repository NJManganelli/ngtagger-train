#!/bin/bash
# Jet charge on the slim tagger tier (jet_charge.py): the per-jet charge caches of every mask, then the analysis.
# Outputs under $JET_CHARGE_OUT (default /Volumes/WDMac/smartpixels_scratch/tagger_slimtier_charge). Rerun-safe: finished
# caches are reused.
set -euo pipefail
PY=${SP_LAUNCHER_PYTHON:-python}
D=$(cd "$(dirname "$0")" && pwd)
export TAGGER_SP_TIER=slim
for m in IIII AAAA AAAI IAAA; do
  $PY -u "$D/jet_charge.py" build --mask "$m"
done
$PY -u "$D/jet_charge.py" analyze
