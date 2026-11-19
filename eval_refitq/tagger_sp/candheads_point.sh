#!/bin/bash
# The input set "candidates + track-quality heads" (common.py: candheads = the candidates and the six track-quality head
# outputs, nothing else) for ONE point, as one job for the heavy lane (run by ops/spheavy from the frozen copy's root).
# It isolates the start-radius head: the fourth set (candmva) is this set plus the start-radius low / median / high.
# The stored jet inputs of the point already hold these inputs (fourth_set_point.sh ran before): nothing is rebuilt, no
# head is trained; only this input set's taggers are trained, every earlier training of the folder is reused.
#   bash eval_refitq/tagger_sp/candheads_point.sh reference | <quantization scenario>
set -u
Q=${1:?reference, or a quantization scenario}
BASE=/Volumes/WDMac/smartpixels_scratch/tagger_slimtier_prompt
LOG=$HOME/smartpixels/scratch_local/spixbits/logs/candheads_set.log
say() { echo "$(date '+%F %T') $Q: $*" | tee -a "$LOG"; }
export PYTHONPATH=$PWD/src
case $Q in y7_*) export TAGGER_SP_PARAM_DIR=$HOME/smartpixels/doc-archive/spix-bits-refit-study/parametrization/prompt_v2_from4744;; esac
if [ "$Q" = reference ]; then      # the same lists as fourth_set_point.sh, with candheads added
  RUNQ=implemented_now
  SETS="baseline track trackmva trackrange trackrangep trackband tracklnr trackstart trackstartq candmva candmvafull candheads"
else
  RUNQ=$Q
  SETS="baseline track trackmva candmva candheads"
fi
say "start in $PWD"
TAGGER_SP_START_REDUCED=1 TAGGER_VARIANTS="$SETS" bash eval_refitq/tagger_sp/run_prompt_quant.sh all $RUNQ $([ "$Q" = reference ] && echo reference_enlarged)
rc=$?
say "tagger run ended rc=$rc"
exit $rc
