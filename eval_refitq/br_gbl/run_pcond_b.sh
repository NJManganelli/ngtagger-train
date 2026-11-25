#!/bin/zsh
# Displacement-dependent price, part B: the 9 inner combinations and the raised-threshold top choices (estimates
# only, nothing evaluated) for the validation and the test sets, then the tuning on the validation set, which writes
# the frozen pick. The test command is run separately afterwards. One guarded job at a time; each step is skipped
# when its output exists.
cd /Users/nmangane/smartpixels/scratch_local/direct_regression_bdt
export DRB_SPLIT=mixed OMP_NUM_THREADS=3 OPENBLAS_NUM_THREADS=3 MKL_NUM_THREADS=3 VECLIB_MAXIMUM_THREADS=3
unset DRB_DISC_BITS DRB_FU5_FULL DRB_FU5_BE
PY=/Users/nmangane/smartpixels/ngtagger-train/.pixi/envs/default/bin/python
O=/Volumes/WDMac/smartpixels_scratch/direct_regression_bdt
L=$O/logs/pcond_b.log
g() { local log=$1; shift; local n=0; while [ $n -lt 3 ]; do
        $PY -B run_guarded.py -- $PY -B "$@" >> $log 2>&1 && return 0; n=$((n+1)); sleep 20; done; return 1; }
echo "start $(date)" >> $L
for R in rkmx_out_d4_n50c rkmx_out_d3_n50c; do
  for S in val test; do
    [ -f $O/eval/pcond_combos_${R}_g_${S}.npz ] || g $L pricecond.py combos --ranker $R --set $S
  done
  [ -f $O/eval/pcond_tune_${R}_g.json ] || g $O/logs/pcond_tune_${R}.log pricecond.py tune --ranker $R
done
date > $O/logs/pcond_b.done
echo "done $(date)" >> $L
