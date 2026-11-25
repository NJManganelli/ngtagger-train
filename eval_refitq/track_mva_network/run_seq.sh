#!/bin/bash
# Run training commands one after the other (ONE job at a time), each under the guard; one line per job in $1.
#   bash run_seq.sh JOBFILE LOG
set -u
cd "$(dirname "$0")"
PY=/Users/nmangane/smartpixels/ngtagger-train/.pixi/envs/default/bin/python
while IFS= read -r line; do
  [ -z "$line" ] && continue
  free=$(df -m / | tail -1 | awk '{print $4}')
  if [ "$free" -lt 12288 ]; then echo "$(date +%T) internal disk $free MB < 12288: stop"; exit 1; fi
  echo "$(date +%T) df free $free MB: $line"
  $PY -B guard.py -- $PY -B train.py $line || echo "$(date +%T) FAILED: $line"
done < "$1"
echo "$(date +%T) all done"
