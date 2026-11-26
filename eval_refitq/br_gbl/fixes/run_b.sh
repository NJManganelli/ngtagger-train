#!/bin/bash
L=/Users/nmangane/smartpixels/scratch_local/br_gbl_fixes/logs
S=/Users/nmangane/smartpixels/scratch_local/br_gbl_fixes/fixchain.py
E=/Users/nmangane/smartpixels/scratch_local/br_gbl_fixes/fixeval.py
LANE=/Users/nmangane/smartpixels/scratch_local/direct_regression_bdt/lane_run.sh
until [ -f $L/jobs_a.txt.DONE ]; do sleep 10; done
echo "$(date +%H:%M:%S) start: retune" >> $L/run.log
bash $LANE $L/eval.log $E retune && echo "$(date +%H:%M:%S) done: retune" >> $L/run.log || { echo "$(date +%H:%M:%S) FAILED: retune" >> $L/run.log; exit 1; }
while read -r line; do
  [ -z "$line" ] && continue
  echo "$(date +%H:%M:%S) start: $line" >> $L/run.log
  if ! bash $LANE $L/lines.log $S $line; then echo "$(date +%H:%M:%S) FAILED: $line" >> $L/run.log; exit 1; fi
  echo "$(date +%H:%M:%S) done: $line" >> $L/run.log
done < $L/jobs_b.txt
touch $L/jobs_b.txt.DONE
