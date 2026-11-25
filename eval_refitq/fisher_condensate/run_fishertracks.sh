#!/bin/bash
# fisherTracks retraining (2026-11-21): OT-only GTT primary vertex (tracks_otv), z0 window "gtt2" (twice the GTT
# association cuts), AAAA; 3 trials per fold for every network; one training at a time (dry run: 0.80 GB).
cd "$(dirname "$0")"
export FC_TRACKS=tracks_otv
PY=~/smartpixels/ngtagger-train/.pixi/envs/default/bin/python
run() { /usr/bin/time -l $PY train_track.py --variant "$1" --scenario AAAA --fold "$2" --seed "$3" --window gtt2 --tag-suffix W --threads 6 > "logs/ft_$1_f$2_s$3.log" 2>&1
        echo "$(date +%H:%M:%S) $1 f$2 s$3 rc=$? $(grep 'best val' logs/ft_$1_f$2_s$3.log | tail -1 | sed 's/.*best val/best val/') peak=$(grep 'maximum resident' logs/ft_$1_f$2_s$3.log | awk '{printf "%.2f GB", $1/1073741824}')"; }
for v in floor refit fc; do
  for f in 0 1 2 3; do for s in 0 1 2; do run $v $f $s; done; done
  $PY select_best.py ${v}W AAAA
done
echo "FT TRACK DONE $(date +%H:%M:%S)"
