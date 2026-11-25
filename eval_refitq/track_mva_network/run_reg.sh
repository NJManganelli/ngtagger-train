#!/bin/bash
# The regression study's runner: python commands one after the other (ONE job at a time), each under guard.py; one
# "script.py args" per line. A copy is executed (never edit a runner while it runs):  bash run_reg.sh JOBFILE
set -u
cd /Users/nmangane/smartpixels/scratch_local/track_mva_shared_network
PY=/Users/nmangane/smartpixels/ngtagger-train/.pixi/envs/default/bin/python
while IFS= read -r line; do
  [ -z "$line" ] && continue
  free=$(df -m / | tail -1 | awk '{print $4}')
  if [ "$free" -lt 12288 ]; then echo "$(date +%T) internal disk $free MB < 12288: stop"; exit 1; fi
  echo "$(date +%T) df free $free MB: $line"
  $PY -B guard.py -- $PY -B $line || echo "$(date +%T) FAILED: $line"
done < "$1"
echo "$(date +%T) all done"
touch "$1.DONE"
