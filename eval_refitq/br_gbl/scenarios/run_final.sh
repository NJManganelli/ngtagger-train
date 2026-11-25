#!/bin/zsh
# After the sweep: the comparison across scenarios (paired with the reference) for both ranker sizes, then the tables.
cd /Users/nmangane/smartpixels/scratch_local/direct_regression_bdt
ROOT=/Volumes/WDMac/smartpixels_scratch/direct_regression_bdt/scenarios
until [ -f $ROOT/logs/all.done ] && [ -f $ROOT/logs/tracks.done ]; do sleep 30; done
export DRB_SPLIT=mixed DRB_QUANT=notruncfloat DRB_ANGLE=both-angles DRB_SCEN_OUT=$ROOT/BRGBL_AAAA_both-angles_notruncfloat DRB_SCEN_TABLES=$ROOT/tables_AAAA_notruncfloat_cap-none
L=$ROOT/logs/final.log
for D in d3 d4; do
  [ -f $ROOT/compare_AAAA_${D}_BRGBL.json ] || scenarios/gr.sh $L scenarios/seval.py compare --size $D
done
scenarios/gr.sh $L scenarios/sreport.py
date > $ROOT/logs/final.done
