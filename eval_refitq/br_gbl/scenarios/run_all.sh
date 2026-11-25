#!/bin/zsh
# The 15 other AAAA scenarios after the reference (run_scen.sh notruncfloat both-angles check), one at a time.
# Order: the angle scenarios at notruncfloat, the quantization scenarios with both angles, then the rest.
cd /Users/nmangane/smartpixels/scratch_local/direct_regression_bdt
ROOT=/Volumes/WDMac/smartpixels_scratch/direct_regression_bdt/scenarios
until [ -f $ROOT/BRGBL_AAAA_both-angles_notruncfloat/logs/done ]; do
  [ -f $ROOT/BRGBL_AAAA_both-angles_notruncfloat/logs/failed ] && exit 1; sleep 30; done
for QA in notruncfloat:bending-only notruncfloat:non-bending-only notruncfloat:neither \
          truncfloat:both-angles trunc4744:both-angles trunc4444:both-angles \
          truncfloat:bending-only trunc4744:bending-only trunc4444:bending-only \
          truncfloat:non-bending-only trunc4744:non-bending-only trunc4444:non-bending-only \
          truncfloat:neither trunc4744:neither trunc4444:neither; do
  Q=${QA%%:*}; A=${QA##*:}
  [ -f $ROOT/BRGBL_AAAA_${A}_${Q}/logs/done ] && continue
  scenarios/run_scen.sh $Q $A
done
date > $ROOT/logs/all.done
