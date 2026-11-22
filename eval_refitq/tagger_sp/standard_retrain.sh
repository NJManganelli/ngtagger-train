#!/bin/bash
# The standard track MVAs with the confirmed inputs (standard_retrain.py).
#   bash eval_refitq/tagger_sp/standard_retrain.sh check
#   bash eval_refitq/tagger_sp/standard_retrain.sh dedicated        the 30 per-scenario models, three light processes
#   bash eval_refitq/tagger_sp/standard_retrain.sh train MODEL ...  (the pooled ones: through the heavy lane)
#   bash eval_refitq/tagger_sp/standard_retrain.sh report OUTDIR
set -u
cd "$(dirname "$0")/../.."
PY=${TAGGER_PY:-/Users/nmangane/smartpixels/ngtagger-train/.pixi/envs/default/bin/python}
ROOT=${STANDARD_RETRAIN_ROOT:-/Volumes/WDMac/smartpixels_scratch/standard_retrain}
export PYTHONPATH=$PWD/src TAGGER_SP_COLLECTION=prompt NTHREAD=${NTHREAD:-2} \
  TAGGER_SP_SPLIT_REFERENCE=/Volumes/WDMac/smartpixels_scratch/two_layer_heads/split_reference_canon_v5.json
mkdir -p "$ROOT/logs"
T="$PY -u eval_refitq/tagger_sp/standard_retrain.py"
case $1 in
  check) $T check ;;
  dedicated)
    for pair in "AAAA AAAI" "IAAA AAII" "IAAI IIAA"; do
      ms=""
      for s in $pair; do ms="$ms old38_$s new_alpha_beta_$s new_none_$s new_alpha_$s new_beta_$s"; done
      $T train --models $ms >> "$ROOT/logs/dedicated_${pair// /_}.log" 2>&1 &
    done
    wait ;;
  train) shift; $T train --models "$@" ;;
  report) $PY -u eval_refitq/tagger_sp/standard_retrain_report.py --out "$2" ;;
esac
