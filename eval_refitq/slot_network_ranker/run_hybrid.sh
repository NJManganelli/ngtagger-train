#!/bin/zsh
# All per-surface trainings of both steps (step 2 on the 4 x 50 forests' narrowed window), one guarded process per
# (surface, size, seed), one after another.
cd /Users/nmangane/smartpixels/scratch_local/slot_network_ranker
PY=/Users/nmangane/smartpixels/ngtagger-train/.pixi/envs/default/bin/python
LOG=/Volumes/WDMac/smartpixels_scratch/slot_network_ranker/logs/train_hybrid.log
for step_groups in "1 IL3 IL4 ID3 ID4" "2 IL1 IL2 ID1 ID2"; do
  set -- ${=step_groups}
  step=$1; shift
  for size in 28 56 102 198 394; do
    for g in "$@"; do
      for seed in 0 1 2; do
        $PY -B guard.py --limit-gb 1.3 -- $PY -B train_nets.py --step $step --group $g --sizes $size --seeds $seed >> $LOG 2>&1 || echo "FAILED step $step $g $size $seed" >> $LOG
      done
    done
  done
done
echo "ALL DONE" >> $LOG
