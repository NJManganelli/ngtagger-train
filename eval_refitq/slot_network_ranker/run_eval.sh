#!/bin/zsh
# One guarded select_eval process per configuration (memory), e.g.
#   ./run_eval.sh full "28 56 102 198 394" "w8a8i12 w6a6i12"
#   ./run_eval.sh outer "28 56 102 198 394" "float w8a8i12 w6a6i12 w8a8i8 w6a6i6"
cd /Users/nmangane/smartpixels/scratch_local/slot_network_ranker
PY=/Users/nmangane/smartpixels/ngtagger-train/.pixi/envs/default/bin/python
LOG=/Volumes/WDMac/smartpixels_scratch/slot_network_ranker/logs/eval_$1.log
mode=$1
for size in ${=2}; do
  for bits in ${=3}; do
    case $mode in
      full) args=(--full) ;;
      outer) args=(--outer-trees) ;;
      shared) args=(--variant shared) ;;
    esac
    $PY -B guard.py --limit-gb 1.3 -- $PY -B select_eval.py $args --sizes $size --bits $bits --boot 200 --out select_eval_${mode}_${size}_${bits} >> $LOG 2>&1 || echo "FAILED $mode $size $bits" >> $LOG
  done
done
echo "ALL DONE" >> $LOG
