#!/bin/bash
# Follow-up of 2026-11-24: prompt inner 2 x 2 + displaced top (chain A) and + displaced 2 x 2 (chain B).
# Plan: doc-archive/br-gbl/DISPLACED_2X2_PLAN.md. One guarded job at a time; the guard lock is shared with other
# agents, so every step retries (every 20 s, up to 90 times) until its output file exists. Validation first for all
# configurations (candidates + tuning, picks frozen), then the test files once.
cd /Users/nmangane/smartpixels/scratch_local/direct_regression_bdt
export DRB_SPLIT=mixed OMP_NUM_THREADS=3
PY=/Users/nmangane/smartpixels/ngtagger-train/.pixi/envs/default/bin/python
O=/Volumes/WDMac/smartpixels_scratch/direct_regression_bdt
L=$O/logs
P=dr22_AAAA_OT_BRGBL
lock_free() {   # the guard's lock file is empty or names a process that is gone
  local pid
  pid=$(cat $L/guarded.lock 2>/dev/null)
  [ -z "$pid" ] || ! ps -p "$pid" >/dev/null 2>&1
}
wait_lock() {   # wait for a free lock, then a short random pause and a second look (the guard's check is not atomic)
  while true; do
    until lock_free; do sleep 1; done
    sleep 0.$((RANDOM % 9 + 1))
    lock_free && return 0
  done
}
step() {   # step <output file> <log file> <dranker args...>
  local out=$1 log=$2; shift 2
  local n=0
  while [ ! -f "$out" ] && [ $n -lt 400 ]; do
    wait_lock
    if ! $PY -B run_guarded.py -- $PY -B dranker.py "$@" >> "$log" 2>&1; then
      # retry only when the shared lock (or the heavy-lane lock) refused the start; stop on any other failure
      tail -2 "$log" | grep -q "another guarded job is running\|heavy-lane lock" || { echo "FAILED: $*" >> $L/${P}_run.log; exit 1; }
    fi
    n=$((n+1))
  done
  [ -f "$out" ] || { echo "FAILED: $*" >> $L/${P}_run.log; exit 1; }
}
CFG=("rkmx_out_d3_n50c d3n20" "rkmx_out_d3_n50c d3n50" "rkmx_out_d4_n50c d3n20" "rkmx_out_d4_n50c d4n50")
for c in "${CFG[@]}"; do
  set -- $c
  step $O/eval/${P}_$1_g_$2_cand_val.npz $L/${P}_$1_$2_cand_val.log cand22 --ranker $1 --size $2 --set val
  step $O/eval/${P}_$1_g_$2_tune.json $L/${P}_$1_$2_tune.log tune22 --ranker $1 --size $2
done
date > $L/${P}_val.done
for c in "${CFG[@]}"; do
  set -- $c
  step $O/eval/${P}_$1_g_$2_cand_test.npz $L/${P}_$1_$2_cand_test.log cand22 --ranker $1 --size $2 --set test
  step $O/eval/${P}_$1_g_$2_test.json $L/${P}_$1_$2_test.log test22 --ranker $1 --size $2
  step $O/eval/${P}_$1_g_$2_verdict.json $L/${P}_$1_$2_report.log report22 --ranker $1 --size $2
done
date > $L/${P}_test.done
