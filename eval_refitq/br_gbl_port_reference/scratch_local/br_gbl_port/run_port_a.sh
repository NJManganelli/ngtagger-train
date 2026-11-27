#!/bin/bash
# Package 1 of CMSSW_PORT_PLAN.md, part A: the line "port" (the final line with the stable phi sort and the read
# widths) on the 13 role files, then its comparison with the final line. Each job goes through the shared lane
# (lane_run.sh -> run_guarded.py, 1.4 GB, 3 threads); before each job a waiting job of another agent goes first.
L=/Users/nmangane/smartpixels/scratch_local/br_gbl_port/logs
B=/Users/nmangane/smartpixels/scratch_local/br_gbl_fixes
P=/Users/nmangane/smartpixels/scratch_local/br_gbl_port
LANE=/Users/nmangane/smartpixels/scratch_local/direct_regression_bdt/lane_run.sh
LK=/Volumes/WDMac/smartpixels_scratch/direct_regression_bdt/logs/guarded.lock
foreign_waiting() { ps -axo command= | grep "lane_run.sh" | grep -v "br_gbl_port" | grep -vq "grep"; }
holder_foreign() { local pid; pid=$(cat $LK 2>/dev/null | tr -dc '0-9'); [ -n "$pid" ] && ps -o command= -p "$pid" 2>/dev/null | grep -v "br_gbl_port" | grep -q "python"; }
yield_turn() {
  if foreign_waiting; then
    echo "$(date +%H:%M:%S) paused: another agent's job is waiting; letting it take the lane first" >> $L/run.log
    until holder_foreign || ! foreign_waiting; do sleep 2; done
    sleep 5
  fi
}
run() {   # log, script, args...
  local log=$1; shift
  yield_turn
  free=$(df -m / | awk 'NR==2{print $4}'); [ "$free" -lt 12500 ] && { echo "$(date +%H:%M:%S) internal disk $free MB: stop" >> $L/run.log; exit 1; }
  wd=$(df -m /Volumes/WDMac | awk 'NR==2{print $4}'); [ "$wd" -lt 5300 ] && { echo "$(date +%H:%M:%S) WDMac $wd MB: stop" >> $L/run.log; exit 1; }
  echo "$(date +%H:%M:%S) start: ${*:2} (internal $free MB, WDMac $wd MB)" >> $L/run.log
  if bash $LANE $log "$@"; then echo "$(date +%H:%M:%S) done: ${*:2}" >> $L/run.log; else echo "$(date +%H:%M:%S) FAILED: ${*:2}" >> $L/run.log; exit 1; fi
}
run $L/fetch.log $B/fixchain.py fetch --cross new --win99 --pair --pairk 4x4 --slots53 --stable --read
run $L/lines.log $B/fixchain.py line --line port --save-tables
run $L/lines.log $B/fixchain.py line --line port --files ttbar:1,ttbar:2,ttbar:3
run $L/lines.log $B/fixchain.py line --line port --files ttbar:5,ttbar:7
run $L/lines.log $B/fixchain.py line --line port --files htt:1,htt:2,htt:3
run $L/eval.log $B/evalbatch.py "--set val --lines final,port --pairs port:final --name val_port" "--set test --lines final,port --pairs port:final --name test_port"
touch $L/run_port_a.DONE
