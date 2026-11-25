#!/bin/zsh
# Displacement-dependent price, part A (no test-set result is computed here): first-stage variables for both rankers,
# the broken-line step-1 chain for 50 trees x depth 3, and the step-2 choices from the saved forests. One guarded job
# at a time; each step is skipped when its output exists; the heavy-lane lock is checked by pricecond.py itself.
cd /Users/nmangane/smartpixels/scratch_local/direct_regression_bdt
export DRB_SPLIT=mixed OMP_NUM_THREADS=3 OPENBLAS_NUM_THREADS=3 MKL_NUM_THREADS=3 VECLIB_MAXIMUM_THREADS=3
unset DRB_DISC_BITS DRB_FU5_FULL DRB_FU5_BE
PY=/Users/nmangane/smartpixels/ngtagger-train/.pixi/envs/default/bin/python
O=/Volumes/WDMac/smartpixels_scratch/direct_regression_bdt
L=$O/logs/pcond_a.log
g() { local n=0; while [ $n -lt 3 ]; do
        $PY -B run_guarded.py -- $PY -B "$@" >> $L 2>&1 && return 0; n=$((n+1)); sleep 20; done; return 1; }
echo "start $(date)" >> $L
# 50 trees x depth 4: the broken-line step-1 chain exists; first-stage variables
[ -f $O/eval/pcond_s1_rkmx_out_d4_n50c_g.json ] || g pricecond.py s1var --ranker rkmx_out_d4_n50c
# 50 trees x depth 3: the broken-line step-1 chain (new files with _g), step-2 forests trained once (validation run)
R=rkmx_out_d3_n50c
[ -f $O/eval/step1_${R}_g_ttbar_f10.npz ] || g partb.py step1 --ranker $R --s1 gbl
[ -f $O/eval/partb_pairs_${R}_g.npz ] || g partb.py pairs --ranker $R --s1 gbl
[ -f $O/eval/partb_windows_${R}_g.json ] || g partb.py window --ranker $R --s1 gbl
[ -f $O/tables/cand2_${R}_g_htt_f05.npz ] || g partb.py cands --ranker $R --s1 gbl
[ -f $O/eval/partb_choice_${R}_g_slots8-4-8-4_val.npz ] || g partb.py step2 --ranker $R --slots 8,4,8,4 --on val --s1 gbl
[ -f $O/eval/pcond_s1_${R}_g.json ] || g pricecond.py s1var --ranker $R
# step-2 choices from the saved forests, every set, both rankers (test sets: estimates of choices only, no result)
for R in rkmx_out_d4_n50c rkmx_out_d3_n50c; do for S in val val_htt test test_htt; do
  [ -f $O/eval/pcond_choice_${R}_g_slots8-4-8-4_${S}.npz ] || g pricecond.py choice --ranker $R --on $S
done; done
date > $O/logs/pcond_a.done
echo "done $(date)" >> $L
