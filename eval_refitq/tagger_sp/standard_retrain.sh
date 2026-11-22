#!/bin/bash
# The standard track MVAs with the confirmed inputs (standard_retrain.py).
#   bash eval_refitq/tagger_sp/standard_retrain.sh check
#   bash eval_refitq/tagger_sp/standard_retrain.sh dedicated        the 30 per-scenario models, three light processes
#   bash eval_refitq/tagger_sp/standard_retrain.sh final            the 36 per-scenario models of the final list
#   bash eval_refitq/tagger_sp/standard_retrain.sh train MODEL ...  (the pooled ones: through the heavy lane)
#   bash eval_refitq/tagger_sp/standard_retrain.sh report OUTDIR
#   bash eval_refitq/tagger_sp/standard_retrain.sh start MODEL ...     the start-radius MVA (standard_retrain_start.py)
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
  final)      # the final list: four angle variants, the d0 check and the 3x budget, per scenario; three light processes
    for pair in "AAAA AAAI" "IAAA AAII" "IAAI IIAA"; do
      ms=""
      for s in $pair; do ms="$ms final_alpha_beta_$s final_none_$s final_alpha_$s final_beta_$s final_nod0var_alpha_beta_$s final_alpha_beta_${s}_3x"; done
      $T train --models $ms >> "$ROOT/logs/final_${pair// /_}.log" 2>&1 &
    done
    wait ;;
  train) shift; $T train --models "$@" ;;
  start) shift; $PY -u eval_refitq/tagger_sp/standard_retrain_start.py train --models "$@" ;;     # peak about 1.8 GB: the lane
  start_diag) shift; $PY -u eval_refitq/tagger_sp/standard_retrain_start_diag.py "$@" ;;
  start_report) $PY -u eval_refitq/tagger_sp/standard_retrain_start.py report --out "$2" ;;
  report) $PY -u eval_refitq/tagger_sp/standard_retrain_report.py --out "$2" ;;
esac
