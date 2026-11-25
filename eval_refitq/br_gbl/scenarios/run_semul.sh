#!/bin/zsh
# The emulation for every role file (TTbar 1, 2, 3, 5, 7, 8, 9, 10: 5 parts; H->tautau 1-5: 3 parts), one guarded job
# at a time; a part is skipped when its output exists.
cd /Users/nmangane/smartpixels/scratch_local/direct_regression_bdt
C=/Volumes/WDMac/smartpixels_scratch/direct_regression_bdt/scenarios/clusters
L=/Volumes/WDMac/smartpixels_scratch/direct_regression_bdt/scenarios/logs/semul.log
for f in 1 2 3 5 7 8 9 10; do for p in 0 1 2 3 4; do
  [ -f $C/ttbar_f$(printf %02d $f)_p$p.npz ] || scenarios/gr.sh $L scenarios/semul.py ttbar $f $p
done; done
for f in 1 2 3 4 5; do for p in 0 1 2; do
  [ -f $C/htt_f$(printf %02d $f)_p$p.npz ] || scenarios/gr.sh $L scenarios/semul.py htt $f $p
done; done
date > /Volumes/WDMac/smartpixels_scratch/direct_regression_bdt/scenarios/logs/semul.done
