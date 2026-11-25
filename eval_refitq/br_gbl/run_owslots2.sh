#!/bin/bash
# The 4 x 4 disc pair alternative (reported, not chosen): its selections, the quality table again (with it; the first
# quality file is kept under a new name), its chain line, the chain table, the tables file.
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
st $D/sel_slots_b44_htt_f05.npz $L/owslots_layoutsel2.log owslots.py layoutsel
[ -f $D/slots_quality_first.json ] || cp $D/slots_quality.json $D/slots_quality_first.json
[ -f $D/slots_quality_with_b44 ] || { mv $D/slots_quality.json $D/slots_quality_v1.json; bash lane_run.sh $L/owslots_quality2.log owslots.py quality && touch $D/slots_quality_with_b44; }
for s in val test; do
  st $D/wchain_slots_b44_${s}.npz $L/owslots_wchain_slots_b44_${s}.log owpr_slots_chain.py wchain --set $s --target 0.99 --tag slots_b44
done
for s in val test; do
  [ -f $D/slots_cells_${s}.json ] && [ ! -f $D/slots_cells_${s}_v1.json ] && mv $D/slots_cells_${s}.json $D/slots_cells_${s}_v1.json
  st $D/slots_cells_${s}.json $L/owslots_cells2_${s}.log owslots.py scells --set $s --names wide0.99 slots_a slots_b slots_b44
done
bash lane_run.sh $L/owslots_sreport.log owslots.py sreport
date > $L/owslots2.done
