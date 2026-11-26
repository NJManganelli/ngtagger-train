#!/bin/bash
# Run one python script of this study per (sample, file) through the shared lane, one job at a time.
#   bash run_lane.sh <script.py> <log name> "<sample> <fnum>" ["<sample> <fnum>" ...] [-- extra args]
# Each job: lane_run.sh -> run_guarded.py (1.4 GB limit, disk guard, shared lock), OMP 3 threads.
D=/Users/nmangane/smartpixels/scratch_local/ot_tf_two_fpga
LANE=/Users/nmangane/smartpixels/ngtagger-train-brgbl/eval_refitq/br_gbl/lane_run.sh
script=$1; shift; name=$1; shift
jobs=(); extra=()
while [ $# -gt 0 ]; do
  if [ "$1" = "--" ]; then shift; extra=("$@"); break; fi
  jobs+=("$1"); shift
done
log=$D/logs/$name.log
for j in "${jobs[@]}"; do
  echo "$(date '+%H:%M:%S') start $script $j ${extra[*]}" >> $log
  bash $LANE $log $D/$script $j "${extra[@]}" || echo "$(date '+%H:%M:%S') FAILED $script $j" >> $log
done
echo "$(date '+%H:%M:%S') all done" >> $log
