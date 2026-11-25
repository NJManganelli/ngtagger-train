#!/bin/zsh
# Finishes the slot-count comparison (board-budget step, item 1) detached from any session: runs the missing
# per-configuration jobs one at a time through the guard, then the collection, then writes a done marker.
cd /Users/nmangane/smartpixels/scratch_local/direct_regression_bdt
export DRB_SPLIT=mixed
PY=/Users/nmangane/smartpixels/ngtagger-train/.pixi/envs/default/bin/python
O=/Volumes/WDMac/smartpixels_scratch/direct_regression_bdt
for R in rkmx_out_d4_n50c rkmx_out_d3_n20c; do
  for C in 0 1 2 3; do
    n=0
    while [ ! -f $O/eval/fu5_est_${R}_${C}.npz ] && [ $n -lt 60 ]; do
      $PY -B run_guarded.py -- $PY -B fu5.py --ranker $R --config $C >> $O/logs/fu5_finish.log 2>&1 || sleep 20
      n=$((n+1))
    done
  done
  n=0
  while [ ! -f $O/eval/fu5_results_${R}.json ] && [ $n -lt 60 ]; do
    $PY -B run_guarded.py -- $PY -B fu5.py --ranker $R --collect > $O/logs/fu5_${R}.log 2>&1 || sleep 20
    n=$((n+1))
  done
done
date > $O/logs/fu5_finish.done
