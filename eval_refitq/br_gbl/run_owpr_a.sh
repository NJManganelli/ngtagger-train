#!/bin/bash
# Outer windows (OUTER_WINDOWS_AND_PAIR_RANKER_PLAN.md, part A, first steps): the window refit, the outer candidates of
# the widest window for every file, the per-target study. One guarded job at a time on the shared lane; each step
# skipped when its output exists; stop at 12 GB free on the internal disk (all outputs there).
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
st $D/windows_wide.json $L/${P}_windows.log owpr.py windows
st $D/widecand_htt_f05.npz $L/${P}_widecands.log owpr.py widecands
st $D/wstudy.json $L/${P}_wstudy.log owpr.py wstudy
date > $L/${P}_a.done
