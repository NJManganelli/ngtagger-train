#!/bin/zsh
# Step-2-only comparison (behind the 4 x 50 forests' step 1) for selected configurations, then the shared variant.
cd /Users/nmangane/smartpixels/scratch_local/slot_network_ranker
PY=/Users/nmangane/smartpixels/ngtagger-train/.pixi/envs/default/bin/python
LOG=/Volumes/WDMac/smartpixels_scratch/slot_network_ranker/logs/eval_outer.log
for cfg in "102 w8a8i12" "394 w8a8i12" "102 float" "102 w8a8i8" "198 w6a6i12" "198 w6a6i6"; do
  set -- ${=cfg}
  $PY -B guard.py --limit-gb 1.3 -- $PY -B select_eval.py --outer-trees --sizes $1 --bits $2 --boot 200 --out select_eval_outer_$1_$2 >> $LOG 2>&1 || echo "FAILED outer $1 $2" >> $LOG
done
./run_shared.sh "102 198"
for size in 102 198; do
  $PY -B guard.py --limit-gb 1.3 -- $PY -B select_eval.py --variant shared --outer-trees --sizes $size --bits w8a8i12 --boot 200 --out select_eval_shared_${size}_w8a8i12 >> $LOG 2>&1 || echo "FAILED shared eval $size" >> $LOG
done
echo "ALL DONE" >> $LOG
