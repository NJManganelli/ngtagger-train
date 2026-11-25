#!/bin/zsh
# One test (coordinator, 2026-11-22): two group bits per disc (the cluster's z sub-plane) in the step-1 and final
# broken-line tables. Ranker 4 x 50, inner slots 8/4/8/4. Detached; each step is skipped if its output exists and
# retried while another guarded job holds the lock. Outputs carry "_gz" / "z" in their names.
cd /Users/nmangane/smartpixels/scratch_local/direct_regression_bdt
export DRB_SPLIT=mixed DRB_DISC_BITS=1
PY=/Users/nmangane/smartpixels/ngtagger-train/.pixi/envs/default/bin/python
O=/Volumes/WDMac/smartpixels_scratch/direct_regression_bdt
R=rkmx_out_d4_n50c
step() {  # step <output file> <command...>
  out=$1; shift; n=0
  while [ ! -f $out ] && [ $n -lt 90 ]; do
    $PY -B run_guarded.py -- $PY -B "$@" >> $O/logs/discbits.log 2>&1 || sleep 20
    n=$((n+1))
  done
}
step $O/eval/partb_step1_${R}_gz.json partb.py step1 --ranker $R --s1 gbl
step $O/eval/partb_pairs_${R}_gz.npz partb.py pairs --ranker $R --s1 gbl
step $O/eval/partb_windows_${R}_gz.json partb.py window --ranker $R --s1 gbl
step $O/tables/cand2_${R}_gz_htt_f05.npz partb.py cands --ranker $R --s1 gbl
step $O/eval/partb_choice_${R}_gz_slots8-4-8-4.npz partb.py step2 --ranker $R --slots 8,4,8,4 --on test --s1 gbl
step $O/eval/partb_choice_${R}_gz_slots8-4-8-4_test_htt.npz partb.py step2 --ranker $R --slots 8,4,8,4 --on test_htt --s1 gbl
step $O/eval/fu5_est_${R}_0z.npz fu5.py --ranker $R --config 0
step $O/eval/fu5_results_${R}_withz.json fu5.py --ranker $R --collect
date > $O/logs/discbits.done
