#!/bin/bash
# One lane job (from the frozen copy's root): the in-job closures of the quantization scenarios on one CMSSW
# study-tier nano, then the planted defects that must make them fail.
#   bash eval_refitq/spixbits/cmssw_closure_job.sh <nano> <out dir> [nev] [--no-defects]
set -u
NANO=$1; OUT=$2; NEV=${3:-}; DEF=${4:-}
PY=${TAGGER_PY:-python}
mkdir -p $OUT
EV=${NEV:+--nev $NEV}
$PY -u eval_refitq/spixbits/cmssw_cluster_closure.py $NANO $EV --out $OUT/cluster.json > $OUT/cluster.log 2>&1; echo "CLUSTER rc=$?"
$PY -u eval_refitq/spixbits/cmssw_inject_closure.py $NANO $EV ${HEADS_NPZ_DIR:+--heads $HEADS_NPZ_DIR} --out $OUT/inject.json --save $OUT/inject.npz > $OUT/inject.log 2>&1; echo "INJECT rc=$?"
[ "$DEF" = "--no-defects" ] && exit 0
for d in facing_flipped residual_negated one_draw_per_event hash_key_moved cap_off angles_swapped range_from_quantized; do
  $PY -u eval_refitq/spixbits/cmssw_cluster_closure.py $NANO $EV --defect $d --out $OUT/cluster_defect_$d.json > $OUT/cluster_defect_$d.log 2>&1
  echo "DEFECT cluster $d rc=$? verdict $(grep -o '"verdict": "[A-Z]*' $OUT/cluster_defect_$d.json 2>/dev/null || echo none) (must be FAIL)"
done
for d in errors_not_following flags_off; do
  $PY -u eval_refitq/spixbits/cmssw_inject_closure.py $NANO $EV --defect $d --out $OUT/inject_defect_$d.json > $OUT/inject_defect_$d.log 2>&1
  echo "DEFECT inject $d rc=$? verdict $(grep -o '"verdict": "[A-Z]*' $OUT/inject_defect_$d.json 2>/dev/null || echo none) (must be FAIL)"
done
