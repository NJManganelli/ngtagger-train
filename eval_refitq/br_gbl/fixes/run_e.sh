#!/bin/bash
L=/Users/nmangane/smartpixels/scratch_local/br_gbl_fixes/logs
E=/Users/nmangane/smartpixels/scratch_local/br_gbl_fixes/fixeval.py
LANE=/Users/nmangane/smartpixels/scratch_local/direct_regression_bdt/lane_run.sh
bash $L/run_lines.sh $L/jobs_e.txt || exit 1
echo "$(date +%H:%M:%S) start: retune (after the mirror fix)" >> $L/run.log
bash $LANE $L/eval.log $E retune && echo "$(date +%H:%M:%S) done: retune" >> $L/run.log || { echo "$(date +%H:%M:%S) FAILED: retune" >> $L/run.log; exit 1; }
bash $L/run_lines.sh $L/jobs_c.txt
