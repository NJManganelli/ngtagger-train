#!/bin/bash
# After all per-track trainings: the remaining jet sets, the evaluations and the figures.
cd "$(dirname "$0")"
PY=~/smartpixels/ngtagger-train/.pixi/envs/default/bin/python
for args in "IIII fc_AAAI" "IIII fcnoang_AAAA" "AAAA fcref_AAAA"; do
  set -- $args
  $PY train_jet.py --cands "$1" --trk "$2" --threads 6 2>&1 | grep -E "jets|Error|Traceback"
done
$PY eval_jets.py > logs/eval_jets.log 2>&1
$PY eval_oof.py > logs/eval_oof.log 2>&1
$PY plots_poc.py > logs/plots_poc.log 2>&1
echo "FINAL DONE $(date +%H:%M:%S)"
