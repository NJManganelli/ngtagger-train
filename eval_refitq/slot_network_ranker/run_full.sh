#!/bin/zsh
# Full network chain for the given sizes and bit widths: network step 1 -> step-1 fit -> narrowed window re-sized
# from it -> step-2 candidates -> step-2 networks trained on them (3 seeds per surface). One guarded job at a time.
#   ./run_full.sh "28 56 102 198 394" "w8a8i12 w6a6i12"
cd /Users/nmangane/smartpixels/scratch_local/slot_network_ranker
PY=/Users/nmangane/smartpixels/ngtagger-train/.pixi/envs/default/bin/python
LOG=/Volumes/WDMac/smartpixels_scratch/slot_network_ranker/logs/train_full.log
for size in ${=1}; do
  for bits in ${=2}; do
    ok=1
    for stage in step1 cands cache; do
      $PY -B guard.py --limit-gb 1.3 -- $PY -B fullchain.py --size $size --bits $bits --stage $stage >> $LOG 2>&1 || { echo "FAILED fullchain $size $bits $stage" >> $LOG; ok=0; break; }
    done
    [[ $ok == 1 ]] || continue
    for g in IL1 IL2 ID1 ID2; do
      for seed in 0 1 2; do
        $PY -B guard.py --limit-gb 1.3 -- $PY -B train_nets.py --step 2 --window net${size}_${bits} --group $g --sizes $size --seeds $seed --bits $bits >> $LOG 2>&1 || echo "FAILED step 2 $size $bits $g $seed" >> $LOG
      done
    done
  done
done
echo "ALL DONE" >> $LOG
