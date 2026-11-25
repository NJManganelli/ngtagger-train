#!/bin/bash
# Displaced inner ranker, part B: tuning on the VALIDATION set (frozen picks written to eval/dr_tune_*). No test file.
set -e
cd /Users/nmangane/smartpixels/scratch_local/direct_regression_bdt
export DRB_SPLIT=mixed OMP_NUM_THREADS=3
PY=/Users/nmangane/smartpixels/ngtagger-train/.pixi/envs/default/bin/python
L=/Volumes/WDMac/smartpixels_scratch/direct_regression_bdt/logs
g() { $PY -B run_guarded.py -- $PY -B dranker.py "$@"; }
for pair in "rkmx_out_d3_n50c d3n20" "rkmx_out_d3_n50c d3n50" "rkmx_out_d4_n50c d3n20" "rkmx_out_d4_n50c d4n50"; do
  set -- $pair
  g tune --ranker $1 --size $2 > $L/dr_tune_$1_$2.log 2>&1
done
date > $L/dr_b.done
