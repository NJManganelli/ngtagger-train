#!/bin/bash
# The 0-bit code tables (prior as is, corrected, corrected and levelled) on the shared lane, one after the other.
L=/Volumes/WDMac/smartpixels_scratch/ot_covariance_bits/logs
LANE=/Users/nmangane/smartpixels/scratch_local/direct_regression_bdt/lane_run.sh
S=/Users/nmangane/smartpixels/scratch_local/ot_covariance_bits/table3.py
while read -r code prior tag; do
  [ -z "$code" ] && continue
  free=$(df -g /Volumes/WDMac | awk 'NR==2{print $4}')
  if [ "$free" -lt 5 ]; then echo "WDMac free ${free} GB < 5: stopping" >> $L/table3.log; exit 1; fi
  bash $LANE $L/table3.log $S run --code "$code" --prior "$prior" --tag "$tag" || { echo "FAIL $tag" >> $L/table3.log; exit 1; }
done < "$1"
echo "JOBS DONE $1" >> $L/table3.log
