#!/bin/bash
# one line per job on the shared lane; args: the job lines (each "line --line NAME [...]")
L=/Users/nmangane/smartpixels/scratch_local/br_gbl_fixes/logs
S=/Users/nmangane/smartpixels/scratch_local/br_gbl_fixes/fixchain.py
LANE=/Users/nmangane/smartpixels/scratch_local/direct_regression_bdt/lane_run.sh
while read -r line; do
  [ -z "$line" ] && continue
  free=$(df -m / | awk 'NR==2{print $4}'); if [ "$free" -lt 12288 ]; then echo "$(date +%H:%M:%S) internal disk low: stop" >> $L/run.log; exit 1; fi
  echo "$(date +%H:%M:%S) start: $line" >> $L/run.log
  if ! bash $LANE $L/lines.log $S $line; then echo "$(date +%H:%M:%S) FAILED: $line" >> $L/run.log; exit 1; fi
  echo "$(date +%H:%M:%S) done: $line" >> $L/run.log
done < "$1"
touch "$1.DONE"
