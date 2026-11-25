#!/bin/bash
# Outer slot counts for the 99 % window (TRAINING_STUDY.md, section of that name): the single-scorer layouts, the
# pooled forest, the disc pair ranker grid, the layout selections, the ranking quality, then the chain lines (pre-fix).
# One guarded job at a time on the shared lane; each step skipped when its output exists; internal disk stop at 12 GB.
cd /Users/nmangane/smartpixels/scratch_local/direct_regression_bdt
L=/Volumes/WDMac/smartpixels_scratch/direct_regression_bdt/logs
D=/Users/nmangane/smartpixels/scratch_local/direct_regression_bdt/outer_windows_pair
st() {
  local out=$1 log=$2; shift 2
  [ -f "$out" ] && return 0
  local free; free=$(df -g / | awk 'NR==2 {print $4}')
  if [ "$free" -lt 13 ]; then echo "$(date) internal disk free ${free} GB: not starting $*" >> $L/owslots_run.log; exit 2; fi
  bash lane_run.sh "$log" "$@" || { echo "$(date) FAILED: $*" >> $L/owslots_run.log; exit 1; }
}
st $D/slots_singles.json $L/owslots_singles.log owslots.py singles
for kk in "4 4" "6 4" "6 6" "8 4" "8 6" "8 8" "16 9"; do
  set -- $kk
  st $D/slots_pair_disc_${1}x${2}.json $L/owslots_pair_${1}x${2}.log owslots.py pairpoint --k3 $1 --k4 $2
done
st $D/slots_pair_all_4x4.json $L/owslots_pair_all.log owslots.py pairpoint --everywhere
st $D/slots_pairs.json $L/owslots_pairs2.log owslots.py pairs
st $D/sel_slots_pairall_htt_f05.npz $L/owslots_layoutsel.log owslots.py layoutsel
st $D/slots_pooled.json $L/owslots_pooled.log owslots.py pooled
st $D/slots_quality.json $L/owslots_quality.log owslots.py quality
for tag in slots_a slots_b; do
  for s in val test; do
    st $D/wchain_${tag}_${s}.npz $L/owslots_wchain_${tag}_${s}.log owpr_slots_chain.py wchain --set $s --target 0.99 --tag $tag
  done
done
for s in val test; do
  st $D/slots_cells_${s}.json $L/owslots_cells_${s}.log owslots.py scells --set $s --names wide0.99 slots_a slots_b
done
date > $L/owslots.done
