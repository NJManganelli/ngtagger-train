#!/bin/bash
# Code tables with the sparse rule "copy" (a sparse (bin, code) set copies the 0-bit training set), then their evaluation.
L=/Volumes/WDMac/smartpixels_scratch/ot_covariance_bits/logs
LANE=/Users/nmangane/smartpixels/scratch_local/direct_regression_bdt/lane_run.sh
S=/Users/nmangane/smartpixels/scratch_local/ot_covariance_bits/table3.py
while read -r code prior tag sparse; do
  [ -z "$code" ] && continue
  free=$(df -g /Volumes/WDMac | awk 'NR==2{print $4}')
  if [ "$free" -lt 5 ]; then echo "WDMac free ${free} GB < 5: stopping" >> $L/table3.log; exit 1; fi
  bash $LANE $L/table3.log $S run --code "$code" --prior "$prior" --tag "$tag" --sparse "$sparse" || { echo "FAILED $tag" >> $L/table3.log; exit 1; }
done < "$1"
for s in val test; do
  bash $LANE $L/eval3.log $S eval --set $s --tags t0corr,km1f,km2f,chi0f,km1c,km2c --name copy_$s || exit 1
done
echo "COPY DONE" >> $L/eval3.log
