#!/bin/zsh
# trees_BRGBL per AAAA scenario (the track-MVA agent's recipes, unchanged, 20 trials; scenarios/smva.py), as each
# scenario's tracks_BRGBL exist; then the comparison against (both-angles, notruncfloat). No networks.
cd /Users/nmangane/smartpixels/scratch_local/direct_regression_bdt
ROOT=/Volumes/WDMac/smartpixels_scratch/direct_regression_bdt/scenarios
PY=/Users/nmangane/smartpixels/ngtagger-train/.pixi/envs/default/bin/python
for QA in notruncfloat:both-angles notruncfloat:bending-only notruncfloat:non-bending-only notruncfloat:neither \
          truncfloat:both-angles trunc4744:both-angles trunc4444:both-angles \
          truncfloat:bending-only trunc4744:bending-only trunc4444:bending-only \
          truncfloat:non-bending-only trunc4744:non-bending-only trunc4444:non-bending-only \
          truncfloat:neither trunc4744:neither trunc4444:neither; do
  Q=${QA%%:*}; A=${QA##*:}
  O=$ROOT/BRGBL_AAAA_${A}_${Q}
  until ls $O/tracks_BRGBL/*/meta_all.json > /dev/null 2>&1; do [ -f $O/logs/failed ] && continue 2; sleep 30; done
  export DRB_QUANT=$Q DRB_ANGLE=$A DRB_SCEN_OUT=$O
  L=$O/logs/mva.log
  ls $O/mva_BRGBL/cache/inputs_BRGBL_*.npz > /dev/null 2>&1 || scenarios/gr.sh $L scenarios/smva.py inputs || { echo "mva FAILED inputs $Q $A" >> $ROOT/logs/mva.log; continue; }
  for W in six start; do
    ls $O/mva_BRGBL/trees/${W}_*_BRGBL/record.json > /dev/null 2>&1 || scenarios/gr.sh $L scenarios/smva.py trees --what $W || { echo "mva FAILED $W $Q $A" >> $ROOT/logs/mva.log; continue 2; }
  done
  [ -f $O/mva_BRGBL/test_rows_BRGBL.npz ] || scenarios/gr.sh $L scenarios/smva.py rows || echo "mva FAILED rows $Q $A" >> $ROOT/logs/mva.log
done
scenarios/gr.sh $ROOT/logs/mva.log scenarios/smva.py compare
date > $ROOT/logs/mva.done
