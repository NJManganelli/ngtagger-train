#!/bin/bash
# Which clusters get dropped (third addendum of doc-archive/br-gbl/COMBINATORICS_PLAN.md): the refits without each
# surface, then the analysis per set, then the report. One guarded job at a time on the shared lane (lane_run.sh);
# each step skipped when its output exists; no new job below 5 GB free on WDMac.
cd /Users/nmangane/smartpixels/scratch_local/direct_regression_bdt
O=/Volumes/WDMac/smartpixels_scratch/direct_regression_bdt
L=$O/logs
P=cmb_AAAA_OT_BRGBL
st() {
  local out=$1 log=$2; shift 2
  [ -f "$out" ] && return 0
  local free; free=$(df -g /Volumes/WDMac | awk 'NR==2 {print $4}')
  if [ "$free" -lt 5 ]; then echo "$(date) WDMac free ${free} GB < 5 GB: not starting $*" >> $L/${P}_dropped_run.log; exit 2; fi
  bash lane_run.sh "$log" "$@" || { echo "$(date) FAILED: $*" >> $L/${P}_dropped_run.log; exit 1; }
}
for s in test val; do
  st $O/eval/${P}_${s}_dropfits.npz $L/${P}_dropfits_${s}.log combi.py dropfits --set $s
  st $O/eval/${P}_dropped_${s}.json $L/${P}_dropped_${s}.log combi.py dropped --set $s
done
st $O/eval/${P}_dropped_report.md $L/${P}_dropreport.log combi.py dropreport
date > $L/${P}_dropped.done
