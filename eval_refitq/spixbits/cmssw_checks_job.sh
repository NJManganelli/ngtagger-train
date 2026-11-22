#!/bin/bash
# One lane job (from the frozen copy's root): the head-level checks of the quantization scenarios stored simultaneously
# in the CMSSW nano, each on its own study-tier nano (an empty path skips that check). HEADS_NPZ_DIR: the Python side's
# per-quantization-scenario heads (default: the scripts' own).
#   bash eval_refitq/spixbits/cmssw_checks_job.sh <out dir> <slim nano with TEST-ONLY outputs> <start-radius nano>
#        <model dir> <closurePrecision nano> <full-tag nano>
set -u
OUT=$1; SLIM=$2; SR=$3; MODELS=$4; HC=$5; FULL=$6
PY=${TAGGER_PY:-python}
S=eval_refitq/spixbits
mkdir -p $OUT
if [ -n "$SLIM" ]; then
  $PY -u $S/cmssw_heads_implementation.py $SLIM ${HEADS_NPZ_DIR:+--heads $HEADS_NPZ_DIR} --out $OUT/implementation.json > $OUT/implementation.log 2>&1; echo "IMPLEMENTATION rc=$?"
fi
if [ -n "$SR" ]; then
  $PY -u $S/cmssw_start_radius_parity.py $SR --models $MODELS --out $OUT/start_radius_parity.json > $OUT/start_radius_parity.log 2>&1
  echo "START-RADIUS rc=$?"
fi
if [ -n "$HC" ]; then
  $PY -u $S/cmssw_inject_closure.py $HC --scenarios notruncfloat --input-check ${HEADS_NPZ_DIR:+--heads $HEADS_NPZ_DIR} --out $OUT/head_input_check.json > $OUT/head_input_check.log 2>&1
  echo "HEAD-INPUT rc=$?"
fi
if [ -n "$FULL" ] && [ -n "$SLIM" ]; then
  $PY -u $S/cmssw_slim_aggregates.py $SLIM $FULL > $OUT/slim_aggregates.json 2> $OUT/slim_aggregates.log; echo "AGGREGATES rc=$?"
fi
