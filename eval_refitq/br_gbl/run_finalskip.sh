#!/bin/bash
# The outer skip in the final fit only (second addendum of doc-archive/br-gbl/COMBINATORICS_PLAN.md): the 63 final fits
# per set, then the picks (validation first: the secondary price), then the report. One guarded job at a time on the
# shared lane (lane_run.sh); each step skipped when its output exists; no new job below 5 GB free on WDMac.
cd /Users/nmangane/smartpixels/scratch_local/direct_regression_bdt
O=/Volumes/WDMac/smartpixels_scratch/direct_regression_bdt
L=$O/logs
P=cmb_AAAA_OT_BRGBL
st() {
  local out=$1 log=$2; shift 2
  [ -f "$out" ] && return 0
  local free; free=$(df -g /Volumes/WDMac | awk 'NR==2 {print $4}')
  if [ "$free" -lt 5 ]; then echo "$(date) WDMac free ${free} GB < 5 GB: not starting $*" >> $L/${P}_finalskip_run.log; exit 2; fi
  bash lane_run.sh "$log" "$@" || { echo "$(date) FAILED: $*" >> $L/${P}_finalskip_run.log; exit 1; }
}
for s in val test; do
  st $O/eval/${P}_${s}_finalskip.npz $L/${P}_finalskip_${s}.log combi.py finalskip --set $s
done
st $O/eval/${P}_finalskip_cells_val.json $L/${P}_fscells_val.log combi.py fscells --set val
st $O/eval/${P}_finalskip_cells_test.json $L/${P}_fscells_test.log combi.py fscells --set test
st $O/eval/${P}_finalskip_report.md $L/${P}_fsreport.log combi.py fsreport
date > $L/${P}_finalskip.done
