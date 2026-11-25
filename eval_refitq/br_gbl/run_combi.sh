#!/bin/bash
# The matrix of outer x inner choices (plan: doc-archive/br-gbl/COMBINATORICS_PLAN.md), in the declared order:
# outer top-only first, then the outer 2 x 2 combinations, then the rest of the 3 x 3, then the TRUTH-ONLY row; each
# step skipped when its output exists; one guarded job at a time on the shared lane (lane_run.sh); validation and test.
cd /Users/nmangane/smartpixels/scratch_local/direct_regression_bdt
O=/Volumes/WDMac/smartpixels_scratch/direct_regression_bdt
L=$O/logs
P=cmb_AAAA_OT_BRGBL
st() { local out=$1 log=$2; shift 2; [ -f "$out" ] && return 0; bash lane_run.sh "$log" "$@" || { echo "FAILED: $*" >> $L/${P}_run.log; exit 1; }; }
for o in 00 01 10 11 02 12 20 21 22 T; do
  for s in val test; do
    st $O/eval/${P}_${s}_o${o}.npz $L/${P}_variant_${s}_o${o}.log combi.py variant --set $s --outer $o
  done
  [ "$o" = "00" ] && for s in test val; do st $O/eval/${P}_diag_${s}.json $L/${P}_diag2_${s}.log combi.py diag --set $s; done
done
st $O/eval/${P}_cells_val.json $L/${P}_cells_val.log combi.py cells --set val
st $O/eval/${P}_cells_test.json $L/${P}_cells_test.log combi.py cells --set test
date > $L/${P}.done
