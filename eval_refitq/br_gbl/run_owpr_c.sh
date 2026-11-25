#!/bin/bash
# Pair ranker, declared secondary (one forest per pair type) and two reported-not-chosen lines (today's 98 % window;
# the diagnostic threshold scan), and the region output with today's full report. One guarded job at a time.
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
st $D/pair0.995_n50_sep.json $L/${P}_ptrain_sep.log owpr.py ptrain --target 0.995 --trees 50 --sep
st $D/pair0.98_n50.json $L/${P}_ptrain98.log owpr.py ptrain --target 0.98 --trees 50
st $D/peval_pair0.995_n50_sep.json $L/${P}_peval_sep.log owpr.py peval --target 0.995 --tag pair0.995_n50_sep
st $D/peval_pair0.98_n50.json $L/${P}_peval98.log owpr.py peval --target 0.98 --tag pair0.98_n50
st $D/pcompare_0.98.json $L/${P}_pcompare98.log owpr.py pcompare --target 0.98
st $D/peval_diag_done $L/${P}_peval_diag.log owpr.py peval --target 0.995 --tag pair0.995_n50
touch $D/peval_diag_done
st $D/region_done $L/${P}_region2.log owpr.py region --names wide0.995 wide0.995_region wide0.99
touch $D/region_done
st $D/geomiss.json $L/${P}_geomiss.log owpr.py geomiss
date > $L/${P}_c.done
