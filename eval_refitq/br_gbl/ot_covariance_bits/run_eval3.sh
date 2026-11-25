#!/bin/bash
# After the code-table builds: their evaluation on validation and test (the shared lane), corrected prior and as is.
L=/Volumes/WDMac/smartpixels_scratch/ot_covariance_bits/logs
LANE=/Users/nmangane/smartpixels/scratch_local/direct_regression_bdt/lane_run.sh
S=/Users/nmangane/smartpixels/scratch_local/ot_covariance_bits/table3.py
until grep -q "JOBS DONE.*jobs_t3" $L/table3.log; do sleep 15; done
for s in val test; do
  bash $LANE $L/eval3.log $S eval --set $s --tags t0corr,km1c,km2c,pc4c,nsc,chi0c,t0lvl --name corr_$s || exit 1
  bash $LANE $L/eval3.log $S eval --set $s --tags t0asis,km2a --name asis_$s || exit 1
done
echo "EVAL3 DONE" >> $L/eval3.log
