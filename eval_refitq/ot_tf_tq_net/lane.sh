#!/bin/bash
# One lane job: bash lane.sh <log name> "<script.py> args" ["<script.py> args" ...]
# lane_run.sh -> run_guarded.py (1.4 GB limit incl. children, disk guard, shared lock), OMP 3 threads; steps in children.
# Exits 1 when the job failed (so drive.sh stops).
D=/Users/nmangane/smartpixels/scratch_local/ot_tf_tq_net
LANE=/Users/nmangane/smartpixels/ngtagger-train-brgbl/eval_refitq/br_gbl/lane_run.sh
name=$1; shift
log=$D/logs/$name.log
echo "$(date '+%H:%M:%S') lane job start: $*" >> $log
export PYTHONDONTWRITEBYTECODE=1
if bash $LANE $log $D/seq.py "$@"; then
  echo "$(date '+%H:%M:%S') lane job done" >> $log
else
  echo "$(date '+%H:%M:%S') lane job FAILED" >> $log
  exit 1
fi
