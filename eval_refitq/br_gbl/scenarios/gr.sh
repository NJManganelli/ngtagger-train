#!/bin/zsh
# Run one command through the shared guard (run_guarded.py, one guarded job at a time across agents), waiting while
# another guarded job holds the lock; after the job, a 3 s pause leaves the lane to other waiters.
# Usage: gr.sh <log> <script.py> [args...]   (cwd: the study folder)
cd /Users/nmangane/smartpixels/scratch_local/direct_regression_bdt
export OMP_NUM_THREADS=3 OPENBLAS_NUM_THREADS=3 MKL_NUM_THREADS=3 VECLIB_MAXIMUM_THREADS=3
PY=/Users/nmangane/smartpixels/ngtagger-train/.pixi/envs/default/bin/python
LOCK=/Volumes/WDMac/smartpixels_scratch/direct_regression_bdt/logs/guarded.lock
log=$1; shift
while true; do
  p=$(cat $LOCK 2>/dev/null)
  if [ -n "$p" ] && ps -p $p > /dev/null 2>&1; then sleep 2; continue; fi
  out=$($PY -B run_guarded.py -- $PY -B "$@" >> $log 2>&1; echo $?)
  if [ "$out" = "1" ] && tail -1 $log | grep -q "another guarded job is running"; then sleep 2; continue; fi
  sleep 3
  exit $out
done
