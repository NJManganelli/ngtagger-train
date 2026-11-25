#!/bin/bash
L=/Volumes/WDMac/smartpixels_scratch/br_gbl_skips/logs
S=/Users/nmangane/smartpixels/scratch_local/br_gbl_skips/adopted_chain.py
LANE=/Users/nmangane/smartpixels/scratch_local/direct_regression_bdt/lane_run.sh
for fl in htt:4 ttbar:8 ttbar:9 ttbar:10 htt:5 ttbar:1 ttbar:2 ttbar:3 ttbar:5 ttbar:7 htt:1 htt:2 htt:3; do
  free=$(df -g /Volumes/WDMac | awk 'NR==2{print $4}')
  if [ "$free" -lt 5 ]; then echo "$(date +%H:%M:%S) WDMac free ${free} GB < 5: stopping" >> $L/run.log; exit 1; fi
  echo "$(date +%H:%M:%S) start: adopted $fl" >> $L/run.log
  if ! bash $LANE $L/adopted.log $S --files $fl; then echo "$(date +%H:%M:%S) FAILED: adopted $fl" >> $L/run.log; exit 1; fi
  echo "$(date +%H:%M:%S) done: adopted $fl" >> $L/run.log
done
touch $L/run_adopted.DONE
