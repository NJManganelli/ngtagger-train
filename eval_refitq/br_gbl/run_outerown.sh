#!/bin/bash
# Where the track's own cluster ends up on the outer surfaces under today's step 1 (TRAINING_STUDY.md, the section of
# that name; descriptive only). One guarded job at a time on the shared lane (lane_run.sh); each step skipped when its
# output exists; no new job below 5 GB free on WDMac.
cd /Users/nmangane/smartpixels/scratch_local/direct_regression_bdt
O=/Volumes/WDMac/smartpixels_scratch/direct_regression_bdt
L=$O/logs
P=cmb_AAAA_OT_BRGBL
st() {
  local out=$1 log=$2; shift 2
  [ -f "$out" ] && return 0
  local free; free=$(df -g /Volumes/WDMac | awk 'NR==2 {print $4}')
  if [ "$free" -lt 5 ]; then echo "$(date) WDMac free ${free} GB < 5 GB: not starting $*" >> $L/${P}_outerown_run.log; exit 2; fi
  bash lane_run.sh "$log" "$@" || { echo "$(date) FAILED: $*" >> $L/${P}_outerown_run.log; exit 1; }
}
for s in test val; do
  st $O/eval/${P}_outerown_${s}.npz $L/${P}_outerown_${s}.log combi.py outerown --set $s
done
st $O/eval/${P}_outerown_report.md $L/${P}_ooreport.log combi.py ooreport
date > $L/${P}_outerown.done
