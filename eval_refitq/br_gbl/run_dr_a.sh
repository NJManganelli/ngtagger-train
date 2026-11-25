#!/bin/bash
# Displaced inner ranker, part A: 12 training trials (training files; validation log-loss), trial selection, and the
# displaced candidate fits on the VALIDATION set. One guarded job at a time. Plan: doc-archive/br-gbl/DISPLACED_RANKER_PLAN.md
set -e
cd /Users/nmangane/smartpixels/scratch_local/direct_regression_bdt
export DRB_SPLIT=mixed OMP_NUM_THREADS=3
PY=/Users/nmangane/smartpixels/ngtagger-train/.pixi/envs/default/bin/python
L=/Volumes/WDMac/smartpixels_scratch/direct_regression_bdt/logs
g() { $PY -B run_guarded.py -- $PY -B dranker.py "$@"; }
for pair in "rkmx_out_d3_n50c 3 20" "rkmx_out_d3_n50c 3 50" "rkmx_out_d4_n50c 3 20" "rkmx_out_d4_n50c 4 50"; do
  set -- $pair
  R=$1; D=$2; N=$3
  for S in 1 2 3; do
    g train --ranker $R --depth $D --trees $N --seed $S > $L/dr_train_${R}_d${D}n${N}s${S}.log 2>&1
  done
  g select --ranker $R --depth $D --trees $N > $L/dr_select_${R}_d${D}n${N}.log 2>&1
  g cand --ranker $R --size d${D}n${N} --set val > $L/dr_cand_${R}_d${D}n${N}_val.log 2>&1
done
date > $L/dr_a.done
