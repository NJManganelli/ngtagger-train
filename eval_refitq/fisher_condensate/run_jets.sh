#!/bin/bash
# Proof of concept (b): every jet input set, one after the other (each ~40 s, < 0.6 GB). Needs the out-of-fold
# per-track predictions of run_track_oof.sh.
cd "$(dirname "$0")"
PY=~/smartpixels/ngtagger-train/.pixi/envs/default/bin/python
for args in "IIII none" "IIII floor_AAAA" "IIII fc_AAAA" "IIII fc_AAAI" "IIII fc_IAAA" \
            "IIII refit_AAAA" "IIII refit_AAAI" "IIII refit_IAAA" \
            "AAAA none" "AAAI none" "IAAA none" \
            "AAAA refit_AAAA" "AAAI refit_AAAI" "IAAA refit_IAAA" "AAAA fcref_AAAA"; do
  set -- $args
  $PY train_jet.py --cands "$1" --trk "$2" --threads 6 2>&1 | grep -E "jets|Error|Traceback"
done
$PY eval_jets.py
echo "JETS DONE $(date +%H:%M:%S)"
