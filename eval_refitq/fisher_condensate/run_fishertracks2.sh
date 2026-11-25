#!/bin/bash
# fisherTracks retraining, part 2 (2026-11-21): after run_fishertracks.sh. The 1.1M network's outputs (best of 3 per fold)
# on all tracks for the reduced networks' matching terms; the reduced networks 25k / 56k / 116k (3 trials per fold, best
# kept) inside the window; the jet trainings with the new per-track outputs; the evaluations. One job at a time.
cd "$(dirname "$0")"
export FC_TRACKS=tracks_otv
PY=~/smartpixels/ngtagger-train/.pixi/envs/default/bin/python
peak() { grep 'maximum resident' "$1" | awk '{printf "%.2f", $1/1073741824}'; }
while pgrep -f run_fishertracks.sh > /dev/null; do sleep 30; done
grep -q "FT TRACK DONE" logs/run_fishertracks.log || { echo "part 1 did not finish"; exit 1; }
/usr/bin/time -l $PY teacher_infer.py --scenario AAAA --model-tag fcWbest > logs/ft_teacher.log 2>&1
echo "$(date +%H:%M:%S) 1.1M outputs rc=$? peak=$(peak logs/ft_teacher.log) GB"
/usr/bin/time -l $PY train_small.py --scenario AAAA --size Ce --folds 0 --trials 1 --epochs 2 --dev --window gtt2 \
    --teacher-tag fcWbest --tag-suffix Wdry > logs/ft_small_dry.log 2>&1
p=$(peak logs/ft_small_dry.log); echo "$(date +%H:%M:%S) reduced dry run rc=$? peak=$p GB"
awk -v p="$p" 'BEGIN{exit !(p < 1.3)}' || { echo "dry run above 1.3 GB: stop (needs the lane)"; exit 1; }
for z in C Ce Bm; do
  /usr/bin/time -l $PY train_small.py --scenario AAAA --size $z --window gtt2 --teacher-tag fcWbest --tag-suffix W \
      > logs/ft_small_$z.log 2>&1
  echo "$(date +%H:%M:%S) reduced $z rc=$? peak=$(peak logs/ft_small_$z.log) GB"
done
for t in floorWbest refitWbest fcWbest smallCW smallCeW smallBmW; do
  /usr/bin/time -l $PY train_jet.py --cands IIII --trk ${t}_AAAA --fill-outside > logs/ft_jet_$t.log 2>&1
  echo "$(date +%H:%M:%S) jets $t rc=$? $(grep 'b eff' logs/ft_jet_$t.log) peak=$(peak logs/ft_jet_$t.log) GB"
done
/usr/bin/time -l $PY eval_window.py > logs/ft_eval_window.log 2>&1; echo "$(date +%H:%M:%S) eval_window rc=$? peak=$(peak logs/ft_eval_window.log) GB"
/usr/bin/time -l $PY eval_jets.py fishertracks_jets > logs/ft_eval_jets.log 2>&1; echo "$(date +%H:%M:%S) eval_jets rc=$? peak=$(peak logs/ft_eval_jets.log) GB"
echo "FT PART2 DONE $(date +%H:%M:%S)"
