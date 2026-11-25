#!/bin/zsh
# Side variant: one shared network per step with a surface input (floating point and 8 bits), step 2 on the
# 4 x 50 forests' narrowed window. One guarded process per (step, size, seed).
cd /Users/nmangane/smartpixels/scratch_local/slot_network_ranker
PY=/Users/nmangane/smartpixels/ngtagger-train/.pixi/envs/default/bin/python
LOG=/Volumes/WDMac/smartpixels_scratch/slot_network_ranker/logs/train_shared.log
for step in 1 2; do
  for size in ${=1}; do
    for seed in 0 1 2; do
      $PY -B guard.py --limit-gb 1.3 -- $PY -B train_nets.py --step $step --variant shared --group $([[ $step == 1 ]] && echo IL3+IL4+ID3+ID4 || echo IL1+IL2+ID1+ID2) --sizes $size --seeds $seed --bits w8a8i12 >> $LOG 2>&1 || echo "FAILED shared $step $size $seed" >> $LOG
    done
  done
done
echo "ALL DONE" >> $LOG
