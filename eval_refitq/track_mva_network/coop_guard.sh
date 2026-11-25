#!/bin/bash
# Run ONE command under guard.py (this study's lock: one of its jobs at a time, < 1.4 GB, 3 threads) after waiting
# for the heavy-lane lock (jobs above 1.5 GB) and, for at most 6 s, for the other agents' guarded light job
# (/Volumes/WDMac/smartpixels_scratch/direct_regression_bdt/logs/guarded.lock; they run back-to-back queues of short
# jobs, so waiting for a gap could take hours).   bash coop_guard.sh script.py args...
PY=/Users/nmangane/smartpixels/ngtagger-train/.pixi/envs/default/bin/python
cd /Users/nmangane/smartpixels/scratch_local/track_mva_shared_network
alive() { local p; p=$(cat "$1" 2>/dev/null | tr -dc '0-9'); [ -n "$p" ] && ps -p "$p" > /dev/null 2>&1; }
lane_alive() { local p; p=$($PY -c "import json;print(json.load(open('$HOME/smartpixels/heavy_lane/heavy.lock')).get('pid',0))" 2>/dev/null); [ -n "$p" ] && [ "$p" != 0 ] && ps -p "$p" > /dev/null 2>&1; }
n=0
while lane_alive || { [ $n -lt 3 ] && alive /Volumes/WDMac/smartpixels_scratch/direct_regression_bdt/logs/guarded.lock; }; do
  [ $((n % 30)) -eq 0 ] && echo "$(date +%T) waiting for the other agent's job"
  n=$((n + 1)); sleep 2
done
exec $PY -B guard.py -- $PY -B "$@"
