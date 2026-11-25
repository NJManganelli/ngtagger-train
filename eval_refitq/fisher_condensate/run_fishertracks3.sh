#!/bin/bash
# fisherTracks retraining, part 3 (2026-11-21, after part 2): old against new at equal trial count.
# Per track: eval_window_trials.py (dry run with 2 bootstrap replicates first). Per jet: the jet tagger fed the FIRST
# trial (seed 0) of the new per-track networks (floor / refit / 1.1M), to set beside the old single-trial networks.
# One job at a time; stop at the first failure or above 1.3 GB.
cd "$(dirname "$0")"
export FC_TRACKS=tracks_otv
PY=~/smartpixels/ngtagger-train/.pixi/envs/default/bin/python
peak() { grep 'maximum resident' "$1" | awk '{printf "%.2f", $1/1073741824}'; }
check() {  # $1 rc, $2 log
  p=$(peak "$2"); echo "$(date +%H:%M:%S) $(basename "$2") rc=$1 peak=$p GB"
  [ "$1" -eq 0 ] || { echo "STOP: failure"; exit 1; }
  awk -v p="$p" 'BEGIN{exit !(p < 1.3)}' || { echo "STOP: above 1.3 GB"; exit 1; }
}
FC_NBOOT=2 /usr/bin/time -l $PY eval_window_trials.py > logs/ft3_eval_trials_dry.log 2>&1; check $? logs/ft3_eval_trials_dry.log
/usr/bin/time -l $PY eval_window_trials.py > logs/ft3_eval_trials.log 2>&1; check $? logs/ft3_eval_trials.log
$PY - <<'PY' || { echo "STOP: copy failed"; exit 1; }
import os, shutil
B = "/Volumes/WDMac/smartpixels_scratch/fisher_condensate/preds"
for t in ("floorW", "refitW", "fcW"):
    for k in range(4):
        src, dst = f"{B}/{t}_AAAA_f{k}_s0.npz", f"{B}/{t}s0_AAAA_f{k}_s0.npz"
        assert not os.path.exists(dst), dst
        shutil.copyfile(src, dst)
print("first-trial copies made")
PY
for t in floorWs0 refitWs0 fcWs0; do
  /usr/bin/time -l $PY train_jet.py --cands IIII --trk ${t}_AAAA --fill-outside > logs/ft3_jet_$t.log 2>&1
  rc=$?; grep 'b eff' logs/ft3_jet_$t.log; check $rc logs/ft3_jet_$t.log
done
/usr/bin/time -l $PY eval_jets.py fishertracks_jets_trials > logs/ft3_eval_jets.log 2>&1; check $? logs/ft3_eval_jets.log
# Diagnostic (the windowed trainings had a third of the training tracks, hence a third of the optimizer steps at 30
# epochs): the network fed the refit's outputs, 1 trial per fold, (i) inside the window at 96 epochs (equal steps to
# the old training), (ii) on all tracks with the OT-only vertex at 30 epochs (the vertex change alone).
for f in 0 1 2 3; do
  /usr/bin/time -l $PY train_track.py --variant refit --scenario AAAA --fold $f --seed 0 --window gtt2 --epochs 96 \
      --tag-suffix Wep96 --threads 6 > logs/ft3_refit_ep96_f$f.log 2>&1; check $? logs/ft3_refit_ep96_f$f.log
done
for f in 0 1 2 3; do
  /usr/bin/time -l $PY train_track.py --variant refit --scenario AAAA --fold $f --seed 0 --tag-suffix Wall --threads 6 \
      > logs/ft3_refit_all_f$f.log 2>&1; check $? logs/ft3_refit_all_f$f.log
done
/usr/bin/time -l $PY eval_window_tags.py fishertracks_refit_diagnostic refit refitWs0 refitWep96 refitWall \
    > logs/ft3_eval_refit_diag.log 2>&1; check $? logs/ft3_eval_refit_diag.log
echo "FT PART3 DONE $(date +%H:%M:%S)"
