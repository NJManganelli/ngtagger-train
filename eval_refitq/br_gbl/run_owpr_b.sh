#!/bin/bash
# Outer windows and pair ranker, after the window choice: the chain with the retrained outer forests (chosen window and
# 99 %), its evaluation, then the pair ranker at the ranking level. One guarded job at a time on the shared lane.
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
st $D/pair0.995_n50.json $L/${P}_ptrain.log owpr.py ptrain --target 0.995 --trees 50
st $D/peval_pair0.995_n50.json $L/${P}_peval.log owpr.py peval --target 0.995 --tag pair0.995_n50
st $D/pcompare_0.995.json $L/${P}_pcompare.log owpr.py pcompare --target 0.995 --single wide0.995
for tag in wide0.995 wide0.99; do
  t=${tag#wide}
  for s in val test; do
    st $D/wchain_${tag}_${s}.npz $L/${P}_wchain_${tag}_${s}.log owpr.py wchain --set $s --target $t --tag $tag
  done
done
for s in val test; do
  st $D/wcells_wide0.995_wide0.99_${s}.json $L/${P}_wcells_${s}.log owpr.py wcells --set $s --names wide0.995 wide0.99
done
date > $L/${P}_b.done
