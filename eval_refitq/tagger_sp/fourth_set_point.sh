#!/bin/bash
# The fourth set of tagger inputs, "candidates + track MVA outputs" (common.py: candmva), for ONE point, as one job for the
# heavy lane (run by ops/spheavy from the frozen copy's root):
#   1. the reduced-form start-radius head of the point, out of fold on the slim tagger tier (start_radius_slim.py --reduced);
#   2. the tagger run in the point's existing folder with the reduced head's outputs added to the jet inputs and the input
#      set candmva trained; every earlier training of the folder is reused.
#   bash eval_refitq/tagger_sp/fourth_set_point.sh reference | <quantization scenario>
# "reference" = unquantized, no cluster limit (folder implemented_now_refheads_enlarged): all four detector scenarios, and
# also candmvafull (the full step-2 head in place of the reduced one) for the SmartPixels detector scenarios.
set -u
Q=${1:?reference, or a quantization scenario}
PY=${TAGGER_PY:-/Users/nmangane/smartpixels/ngtagger-train/.pixi/envs/default/bin/python}
BASE=/Volumes/WDMac/smartpixels_scratch/tagger_slimtier_prompt
LOG=$HOME/smartpixels/scratch_local/spixbits/logs/fourth_set.log
say() { echo "$(date '+%F %T') $Q: $*" | tee -a "$LOG"; }
export PYTHONPATH=$PWD/src TAGGER_SP_TIER=slim TAGGER_SP_COLLECTION=prompt SLIMTIER_INVENTORY_DIR=$BASE/inventory
case $Q in y7_*) export TAGGER_SP_PARAM_DIR=$HOME/smartpixels/doc-archive/spix-bits-refit-study/parametrization/prompt_v2_from4744;; esac
if [ "$Q" = reference ]; then
  export TAGGER_SP_HEADSET=reference_enlarged
  MASKS="IIII AAAA AAAI IAAA"; RUNQ=implemented_now
  SETS="baseline track trackmva trackrange trackrangep trackband tracklnr trackstart trackstartq candmva candmvafull"
else
  export TAGGER_SP_QUANT=$Q TAGGER_SP_HEADSET=quantization_enlarged TAGGER_SP_CANDIDATES=reencoded
  MASKS="AAAA AAAI IAAA"; RUNQ=$Q
  SETS="baseline track trackmva candmva"
fi
say "start in $PWD"
for step in features train check; do
  $PY -u eval_refitq/tagger_sp/start_radius_slim.py $step --reduced --masks $MASKS >> "$LOG" 2>&1 || { say "reduced start-radius head, $step FAILED"; exit 1; }
  say "reduced start-radius head: $step done"
done
unset TAGGER_SP_QUANT TAGGER_SP_HEADSET TAGGER_SP_CANDIDATES          # run_prompt_quant.sh sets them itself
TAGGER_SP_START_REDUCED=1 TAGGER_VARIANTS="$SETS" bash eval_refitq/tagger_sp/run_prompt_quant.sh all $RUNQ $([ "$Q" = reference ] && echo reference_enlarged)
rc=$?
say "tagger run ended rc=$rc"
exit $rc
