#!/bin/zsh
# Item 3, ranker size scan on the mixed chain (regression-fitted step 1, slots 8/4/8/4, ladder-bit final fit).
# Detached; each step skipped if its output exists, retried while another guarded job holds the lock.
cd /Users/nmangane/smartpixels/scratch_local/direct_regression_bdt
export DRB_SPLIT=mixed
unset DRB_DISC_BITS
PY=/Users/nmangane/smartpixels/ngtagger-train/.pixi/envs/default/bin/python
O=/Volumes/WDMac/smartpixels_scratch/direct_regression_bdt
step() { out=$1; shift; n=0
  while [ ! -f $out ] && [ $n -lt 120 ]; do
    $PY -B run_guarded.py -- $PY -B "$@" >> $O/logs/rankscan.log 2>&1 || sleep 20
    n=$((n+1))
  done
}
for C in "3 10" "3 35" "3 50" "4 20" "4 35"; do
  set -- ${=C}; B=rkmx_out_d$1_n$2; R=${B}c
  step $O/logs/$B.json rank.py train --variant out --depth $1 --trees $2
  step $O/eval/sel_${R}_htt_f05.npz rank.py resel --name $B --caps 64,32,8,4,64,32,8,4 --out $R
  step $O/eval/partb_step1_$R.json partb.py step1 --ranker $R
  step $O/eval/partb_pairs_$R.npz partb.py pairs --ranker $R
  step $O/eval/partb_windows_$R.json partb.py window --ranker $R
  step $O/tables/cand2_${R}_htt_f05.npz partb.py cands --ranker $R
  step $O/eval/partb_choice_${R}_slots8-4-8-4.npz partb.py step2 --ranker $R --slots 8,4,8,4 --on test
  step $O/eval/partb_choice_${R}_slots8-4-8-4_test_htt.npz partb.py step2 --ranker $R --slots 8,4,8,4 --on test_htt
  step $O/eval/fu5_est_${R}_0.npz fu5.py --ranker $R --config 0
done
$PY -B run_guarded.py -- $PY -B fu6.py > $O/logs/fu6_rankscan.log 2>&1 || { sleep 60; $PY -B run_guarded.py -- $PY -B fu6.py > $O/logs/fu6_rankscan.log 2>&1; }
date > $O/logs/rankscan.done
