#!/bin/bash
# After the distillation trainings: jet taggers on IIII candidates + distilled per-track outputs (one at a time),
# then the evaluations.
cd "$(dirname "$0")"
PY=~/smartpixels/ngtagger-train/.pixi/envs/default/bin/python
until grep -q "SMALL DONE" logs/run_small.log; do sleep 30; done
for trk in smallC_AAAA smallCe_AAAA smallBm_AAAA smallCe_AAAI smallCe_IAAA; do
  /usr/bin/time -l $PY train_jet.py --cands IIII --trk $trk --threads 6 > logs/jet_$trk.log 2>&1
  echo "$(date +%H:%M:%S) jets IIII $trk $(grep 'b eff' logs/jet_$trk.log) peak=$(grep 'maximum resident' logs/jet_$trk.log | awk '{printf "%.2f GB", $1/1073741824}')"
done
$PY eval_jets.py > logs/eval_jets2.log 2>&1
$PY eval_distill.py > logs/eval_distill.log 2>&1
echo "AFTER DONE $(date +%H:%M:%S)"
