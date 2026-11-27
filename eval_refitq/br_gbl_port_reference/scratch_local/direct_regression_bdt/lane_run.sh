#!/bin/bash
# Run ONE command through run_guarded.py on the shared lane: wait until the guard lock is free (it is shared with the
# sweep agent, which runs short jobs back to back), pause briefly, look again, then start; retry while the lock refuses.
#   bash lane_run.sh <log file> <script.py> [args...]
cd /Users/nmangane/smartpixels/scratch_local/direct_regression_bdt
export DRB_SPLIT=mixed OMP_NUM_THREADS=3
PY=/Users/nmangane/smartpixels/ngtagger-train/.pixi/envs/default/bin/python
L=/Volumes/WDMac/smartpixels_scratch/direct_regression_bdt/logs
log=$1; shift
lock_free() { local pid; pid=$(cat $L/guarded.lock 2>/dev/null | tr -dc '0-9'); [ -z "$pid" ] || ! ps -p "$pid" >/dev/null 2>&1; }
for n in $(seq 1 400); do
  while true; do
    until lock_free; do sleep 1; done
    sleep 0.$((RANDOM % 9 + 1))
    lock_free && break
  done
  if $PY -B run_guarded.py -- $PY -B "$@" >> "$log" 2>&1; then exit 0; fi
  tail -2 "$log" | grep -q "another guarded job is running\|heavy-lane lock" || exit 1
done
exit 1
