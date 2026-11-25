#!/bin/bash
# Pair ranker, the declared larger size (100 trees x depth 3; the 50-tree form is below today's single scorers on
# validation) on the chosen window, and the same on today's window (reported, not chosen); then the tables file.
cd /Users/nmangane/smartpixels/scratch_local/direct_regression_bdt
L=/Volumes/WDMac/smartpixels_scratch/direct_regression_bdt/logs
D=/Users/nmangane/smartpixels/scratch_local/direct_regression_bdt/outer_windows_pair
P=owpr_AAAA_OT_BRGBL
st() {
  local out=$1 log=$2; shift 2
  [ -f "$out" ] && return 0
  local free; free=$(df -g / | awk 'NR==2 {print $4}')
  if [ "$free" -lt 13 ]; then echo "$(date) internal disk free ${free} GB: not starting $*" >> $L/${P}_run.log; exit 2; fi
  bash lane_run.sh "$log" "$@" || { echo "$(date) FAILED: $*" >> $L/${P}_run.log; exit 1; }
}
st $D/pair0.995_n100.json $L/${P}_ptrain100.log owpr.py ptrain --target 0.995 --trees 100
st $D/peval_pair0.995_n100.json $L/${P}_peval100.log owpr.py peval --target 0.995 --tag pair0.995_n100
st $D/pair0.98_n100.json $L/${P}_ptrain98_100.log owpr.py ptrain --target 0.98 --trees 100
st $D/peval_pair0.98_n100.json $L/${P}_peval98_100.log owpr.py peval --target 0.98 --tag pair0.98_n100
bash lane_run.sh $L/${P}_owreport2.log owpr.py owreport
date > $L/${P}_d.done
