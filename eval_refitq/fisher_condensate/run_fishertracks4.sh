#!/bin/bash
# fisherTracks, correction of the under-training (2026-11-21, the coordinator's option 3): the 1.1M network fed OT track
# + vertex + clusters inside the window, OT-only vertex, 96 epochs (equal optimizer steps to the old 30 epochs on all
# tracks), 1 trial per fold (seed 0); its per-track table and the jet number at equal trial count. One job at a time;
# stop at the first failure or above 1.45 GB. Checkpoints and predictions go to WDMac (BIG/preds, BIG/jetpreds).
cd "$(dirname "$0")"
export FC_TRACKS=tracks_otv
PY=~/smartpixels/ngtagger-train/.pixi/envs/default/bin/python
peak() { grep 'maximum resident' "$1" | awk '{printf "%.2f", $1/1073741824}'; }
check() {
  p=$(peak "$2"); echo "$(date +%H:%M:%S) $(basename "$2") rc=$1 peak=$p GB $(grep -h 'best val\|b eff' "$2" | tail -1)"
  [ "$1" -eq 0 ] || { echo "STOP: failure"; exit 1; }
  awk -v p="$p" 'BEGIN{exit !(p < 1.45)}' || { echo "STOP: above 1.45 GB"; exit 1; }
}
for f in 0 1 2 3; do
  /usr/bin/time -l $PY train_track.py --variant fc --scenario AAAA --fold $f --seed 0 --window gtt2 --epochs 96 \
      --tag-suffix Wep96 --threads 6 > logs/ft4_fc_ep96_f$f.log 2>&1; check $? logs/ft4_fc_ep96_f$f.log
done
/usr/bin/time -l $PY eval_window_tags.py fishertracks_fc_equalsteps fc fcWs0 fcWep96 > logs/ft4_eval_fc.log 2>&1
check $? logs/ft4_eval_fc.log
/usr/bin/time -l $PY train_jet.py --cands IIII --trk fcWep96_AAAA --fill-outside > logs/ft4_jet_fcWep96.log 2>&1
check $? logs/ft4_jet_fcWep96.log
/usr/bin/time -l $PY eval_jets.py fishertracks_jets_equalsteps > logs/ft4_eval_jets.log 2>&1; check $? logs/ft4_eval_jets.log
echo "FT PART4 DONE $(date +%H:%M:%S)"
