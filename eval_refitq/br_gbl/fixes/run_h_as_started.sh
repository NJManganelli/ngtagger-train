#!/bin/bash
# The extra line (addendum 20:00): after jobs_g, let a waiting OT-agent job take the lane first, then queue behind it.
L=/Users/nmangane/smartpixels/scratch_local/br_gbl_fixes/logs
B=/Users/nmangane/smartpixels/scratch_local/br_gbl_fixes
LANE=/Users/nmangane/smartpixels/scratch_local/direct_regression_bdt/lane_run.sh
LK=/Volumes/WDMac/smartpixels_scratch/direct_regression_bdt/logs/guarded.lock
until [ -f $L/jobs_g.txt.DONE ]; do sleep 5; done
if pgrep -f "ot_tf_brgbl" >/dev/null 2>&1; then
  echo "$(date +%H:%M:%S) paused: an OT-agent job is waiting; letting it take the lane first" >> $L/run.log
  while pgrep -f "ot_tf_brgbl" >/dev/null 2>&1; do
    pid=$(cat $LK 2>/dev/null | tr -dc '0-9')
    if [ -n "$pid" ] && ps -o command= -p "$pid" 2>/dev/null | grep -q "ot_tf_brgbl"; then
      echo "$(date +%H:%M:%S) the OT agent's job holds the lane (pid $pid); queueing behind it" >> $L/run.log; break
    fi
    sleep 2
  done
  sleep 5
fi
bash $L/run_lines.sh $L/jobs_h.txt || exit 1
T="--lines rebuild,pair99,pair99b3r --pairs pair99b3r:pair99,pair99b3r:rebuild"
echo "$(date +%H:%M:%S) start: evaluations of the extra line" >> $L/run.log
bash $LANE $L/eval.log $B/evalbatch.py "--set val $T --name val_extra" "--set test $T --name test_extra" && echo "$(date +%H:%M:%S) done: evaluations of the extra line" >> $L/run.log
