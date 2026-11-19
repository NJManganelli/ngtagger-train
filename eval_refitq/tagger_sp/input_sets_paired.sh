#!/bin/bash
# The paired comparisons of the same input set at two points, for the input-sets results file (input_sets_table.py):
# every quantization point given against the reference ("unquantized, no cluster limit") and against 4/7/4/4
# (analyze.py --paired-with: same test events, same bootstrap replicates). One lane job (run by ops/spheavy from the
# frozen copy's root): a comparison peaks at 1.7 GB of memory, above the 1.5 GB guideline, and takes about 2.5 minutes.
#   bash eval_refitq/tagger_sp/input_sets_paired.sh POINT...
set -u
PY=${TAGGER_PY:-/Users/nmangane/smartpixels/ngtagger-train/.pixi/envs/default/bin/python}
BASE=/Volumes/WDMac/smartpixels_scratch/tagger_slimtier_prompt
PARAMS=$HOME/smartpixels/doc-archive/spix-bits-refit-study/parametrization
rc=0
for Q in "$@"; do
  DIR=${Q}_qheads_enlarged_reencoded
  PARAM=$PARAMS/prompt_v2; case $Q in y7_*) PARAM=$PARAMS/prompt_v2_from4744;; esac
  for R in implemented_now_refheads_enlarged up_y_7b_qheads_enlarged_reencoded; do
    [ "$R" = "$DIR" ] && continue
    if TAGGER_SP_TIER=slim TAGGER_SP_COLLECTION=prompt SLIMTIER_INVENTORY_DIR=$BASE/inventory TAGGER_SP_QUANT=$Q TAGGER_SP_START_REDUCED=1 \
       TAGGER_SP_HEADSET=quantization_enlarged TAGGER_SP_CANDIDATES=reencoded TAGGER_SP_PARAM_DIR=$PARAM PYTHONPATH=$PWD/src \
       $PY eval_refitq/tagger_sp/analyze.py --boot 300 --paired-with "$BASE/$R" >> "$BASE/$DIR/logs/paired.log" 2>&1
    then echo "$(date '+%F %T') $Q against $R: done"; else echo "$(date '+%F %T') $Q against $R: FAILED"; rc=1; fi
  done
done
exit $rc
