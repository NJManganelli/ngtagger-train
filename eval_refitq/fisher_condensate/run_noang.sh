#!/bin/bash
# Angle switch for the fit-free per-track model (AAAA): the same frozen configuration with every angle-derived window
# cluster feature set to 0. Started after run_track_oof.sh's first stream; one process at a time.
cd "$(dirname "$0")"
PY=~/smartpixels/ngtagger-train/.pixi/envs/default/bin/python
for f in 0 1 2 3; do
  $PY train_track.py --variant fcnoang --scenario AAAA --fold $f --threads 4 > logs/oof_fcnoang_AAAA_f$f.log 2>&1
  echo "$(date +%H:%M:%S) fcnoang AAAA f$f rc=$? $(tail -1 logs/oof_fcnoang_AAAA_f$f.log)"
done
echo "NOANG DONE $(date +%H:%M:%S)"
