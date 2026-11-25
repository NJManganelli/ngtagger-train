#!/bin/zsh
# tracks_BRGBL (recommended selection, kept trial of 50 trees x depth 3) per AAAA scenario, as each scenario finishes;
# the track-MVA agent's chain code on the scenario's folders (scenarios/stracks.py). One guarded job at a time.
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
  until [ -f $O/logs/done ]; do [ -f $O/logs/failed ] && exit 1; sleep 30; done
  K=$($PY -c "import json;print(json.load(open('$O/eval/spick_d3.json'))['kept_ranker'])")
  [ -f $O/tracks_BRGBL/$K/meta_all.json ] && continue
  if [ $Q = notruncfloat ]; then CAP=none; elif [ $A = both-angles -o $A = bending-only ]; then CAP=pt; else CAP=random; fi
  DRB_SPLIT=mixed DRB_QUANT=$Q DRB_ANGLE=$A DRB_SCEN_OUT=$O DRB_SCEN_TABLES=$ROOT/tables_AAAA_${Q}_cap-${CAP} \
    scenarios/gr.sh $O/logs/tracks.log scenarios/stracks.py --size d3 || { echo "tracks FAILED $Q $A $(date)" >> $ROOT/logs/tracks.log; continue; }
done
date > $ROOT/logs/tracks.done
