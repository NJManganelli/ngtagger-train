#!/bin/bash
# Displaced inner ranker, part C: the TEST files, once, with the frozen picks of part B (eval/dr_tune_*).
set -e
cd /Users/nmangane/smartpixels/scratch_local/direct_regression_bdt
export DRB_SPLIT=mixed OMP_NUM_THREADS=3
PY=/Users/nmangane/smartpixels/ngtagger-train/.pixi/envs/default/bin/python
L=/Volumes/WDMac/smartpixels_scratch/direct_regression_bdt/logs
g() { $PY -B run_guarded.py -- $PY -B dranker.py "$@"; }
for pair in "rkmx_out_d3_n50c d3n20" "rkmx_out_d3_n50c d3n50" "rkmx_out_d4_n50c d3n20" "rkmx_out_d4_n50c d4n50"; do
  set -- $pair
  g cand --ranker $1 --size $2 --set test > $L/dr_cand_$1_$2_test.log 2>&1
  g test --ranker $1 --size $2 > $L/dr_test_$1_$2.log 2>&1
  g report --ranker $1 --size $2 > $L/dr_report_$1_$2.md 2>&1
done
date > $L/dr_c.done
