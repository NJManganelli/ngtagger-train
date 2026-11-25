#!/bin/zsh
# Headline of the reported chain with the plain broken-line step 1 (ruling 2026-11-24): the missing inner 2 x 2.
cd /Users/nmangane/smartpixels/scratch_local/direct_regression_bdt
export DRB_SPLIT=mixed DRB_FU5_FULL=1
unset DRB_DISC_BITS
PY=/Users/nmangane/smartpixels/ngtagger-train/.pixi/envs/default/bin/python
O=/Volumes/WDMac/smartpixels_scratch/direct_regression_bdt
for R in rkmx_out_d4_n50c rkmx_out_d3_n20c; do n=0
  while [ ! -f $O/eval/fu5_est_${R}_1full.npz ] && [ $n -lt 30 ]; do
    $PY -B run_guarded.py -- $PY -B fu5.py --ranker $R --config 1 >> $O/logs/fu7_chain.log 2>&1 || sleep 20; n=$((n+1)); done
done
$PY -B run_guarded.py -- $PY -B fu7.py > $O/logs/fu7_reported_chain.log 2>&1
date > $O/logs/fu7.done
