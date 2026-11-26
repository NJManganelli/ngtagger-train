#!/bin/bash
# The final run (FIX_PACKAGE.md, addendum 22:05). Alternates in the lane: before each job, if another agent's job is
# waiting for the lock, it takes the lock first.
L=/Users/nmangane/smartpixels/scratch_local/br_gbl_fixes/logs
B=/Users/nmangane/smartpixels/scratch_local/br_gbl_fixes
LANE=/Users/nmangane/smartpixels/scratch_local/direct_regression_bdt/lane_run.sh
LK=/Volumes/WDMac/smartpixels_scratch/direct_regression_bdt/logs/guarded.lock
foreign_waiting() { ps -axo command= | grep "lane_run.sh" | grep -v "br_gbl_fixes" | grep -vq "grep"; }
holder_foreign() { local pid; pid=$(cat $LK 2>/dev/null | tr -dc '0-9'); [ -n "$pid" ] && ps -o command= -p "$pid" 2>/dev/null | grep -v "br_gbl_fixes" | grep -q "python"; }
yield_turn() {
  if foreign_waiting; then
    echo "$(date +%H:%M:%S) paused: another agent's job is waiting; letting it take the lane first" >> $L/run.log
    until holder_foreign || ! foreign_waiting; do sleep 2; done
    echo "$(date +%H:%M:%S) the other agent's job holds the lane (or left); queueing behind it" >> $L/run.log
    sleep 5
  fi
}
run() {   # log, script, args...
  local log=$1; shift
  yield_turn
  free=$(df -m / | awk 'NR==2{print $4}'); [ "$free" -lt 12288 ] && { echo "$(date +%H:%M:%S) internal disk low: stop" >> $L/run.log; exit 1; }
  echo "$(date +%H:%M:%S) start: ${*:2}" >> $L/run.log
  if bash $LANE $log "$@"; then echo "$(date +%H:%M:%S) done: ${*:2}" >> $L/run.log; else echo "$(date +%H:%M:%S) FAILED: ${*:2}" >> $L/run.log; exit 1; fi
}
run $L/lines.log $B/fixchain.py trainpair --pairk 4x4
run $L/lines.log $B/fixchain.py fetch --cross new --win99 --pair --pairk 4x4 --slots53
run $L/lines.log $B/fixchain.py line --line final
run $L/lines.log $B/fixchain.py line --line final2r
run $L/lines.log $B/fixchain.py line --line final2
A="--lines rebuild,final,pair99b3r --pairs final:rebuild,final:pair99b3r"
C="--lines final,final2r,final2 --pairs final2r:final,final2:final"
run $L/eval.log $B/evalbatch.py "--set val $A --name val_final" "--set test $A --name test_final" "--set val $C --name val_final_cost" "--set test $C --name test_final_cost"
touch $L/run_final.DONE
