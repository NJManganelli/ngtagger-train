#!/bin/bash
# Runs the job lines of a job file one after the other on the shared lane (the combinatorics study's guard lock, via its
# lane_run.sh); stops at the first failure or when WDMac has less than 5 GB free.   bash run_skips.sh <jobfile>
L=/Volumes/WDMac/smartpixels_scratch/br_gbl_skips/logs
S=/Users/nmangane/smartpixels/scratch_local/br_gbl_skips/skips.py
LANE=/Users/nmangane/smartpixels/scratch_local/direct_regression_bdt/lane_run.sh
while read -r line; do
  [ -z "$line" ] && continue
  free=$(df -g /Volumes/WDMac | awk 'NR==2{print $4}')
  if [ "$free" -lt 5 ]; then echo "$(date +%H:%M:%S) WDMac free ${free} GB < 5: stopping" >> $L/run.log; exit 1; fi
  echo "$(date +%H:%M:%S) start: $line" >> $L/run.log
  if ! bash $LANE $L/jobs.log $S $line; then echo "$(date +%H:%M:%S) FAILED: $line" >> $L/run.log; exit 1; fi
  echo "$(date +%H:%M:%S) done: $line" >> $L/run.log
done < "$1"
touch "$1.DONE"
