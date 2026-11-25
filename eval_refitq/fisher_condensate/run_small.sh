#!/bin/bash
# Distillation, final protocol (frozen after development on fold-0 validation events): four folds, 3 trials per fold,
# best-1 and best-3; one training process at a time (each < 1.3 GB measured), outside the lane.
cd "$(dirname "$0")"
PY=~/smartpixels/ngtagger-train/.pixi/envs/default/bin/python
run() { /usr/bin/time -l $PY train_small.py --scenario "$1" --size "$2" --trials 3 --epochs 30 --threads 6 > "logs/small_$2_$1.log" 2>&1
        echo "$(date +%H:%M:%S) small $2 $1 rc=$? peak=$(grep 'maximum resident' logs/small_$2_$1.log | awk '{printf "%.2f GB", $1/1073741824}')"; }
run AAAA Ce
run AAAA C
run AAAA Bm
run AAAI Ce
run IAAA Ce
echo "SMALL DONE $(date +%H:%M:%S)"
