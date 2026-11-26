#!/bin/bash
# After jobs_c ends: wait until the OT track-finding agent's job holds the shared lane's lock (coordinator's request,
# 2026-11-25 ~19:50 CST), then queue behind it: the evaluations, then the held-back job (jobs_g.txt).
L=/Users/nmangane/smartpixels/scratch_local/br_gbl_fixes/logs
B=/Users/nmangane/smartpixels/scratch_local/br_gbl_fixes
LANE=/Users/nmangane/smartpixels/scratch_local/direct_regression_bdt/lane_run.sh
LK=/Volumes/WDMac/smartpixels_scratch/direct_regression_bdt/logs/guarded.lock
until [ -f $L/jobs_c.txt.DONE ]; do sleep 5; done
echo "$(date +%H:%M:%S) paused: waiting for the OT agent's job to hold the lane" >> $L/run.log
while true; do
  pid=$(cat $LK 2>/dev/null | tr -dc '0-9')
  if [ -n "$pid" ] && ps -o command= -p "$pid" 2>/dev/null | grep -q "ot_tf_brgbl"; then
    echo "$(date +%H:%M:%S) the OT agent's job holds the lane (pid $pid); queueing behind it" >> $L/run.log; break
  fi
  if ! ps -p 34519 >/dev/null 2>&1 && ! pgrep -f "ot_tf_brgbl" >/dev/null 2>&1; then
    echo "$(date +%H:%M:%S) the OT agent's waiter is gone without holding the lane; continuing" >> $L/run.log; break
  fi
  sleep 2
done
sleep 5
M="--lines bits0,fix12345,bits3,bits4 --pairs fix12345:bits0,bits3:fix12345,bits4:bits3,bits3:bits0,bits4:bits0"
R="--lines bits0,bits2r,bits3r,bits4r,fix12345 --pairs bits2r:bits0,bits3r:bits2r,bits4r:bits3r,bits2r:fix12345,bits3r:fix12345,bits4r:fix12345"
C="--lines bits0,bits2c,bits3c,bits4c,fix12345 --pairs bits2c:bits0,bits3c:bits2c,bits4c:bits3c,bits2c:fix12345,bits3c:fix12345,bits4c:fix12345"
T="--lines rebuild,pair99,fix12345 --pairs pair99:rebuild,fix12345:rebuild"
echo "$(date +%H:%M:%S) start: evaluations" >> $L/run.log
bash $LANE $L/eval.log $B/evalbatch.py "--set val $M --name val_bits" "--set test $M --name test_bits" \
  "--set val $R --name val_bitsdisc" "--set test $R --name test_bitsdisc" "--set val $C --name val_bitscopy" "--set test $C --name test_bitscopy" \
  "--set val $T --name val_total" "--set test $T --name test_total" && echo "$(date +%H:%M:%S) done: evaluations" >> $L/run.log
bash $L/run_lines.sh $L/jobs_g.txt
