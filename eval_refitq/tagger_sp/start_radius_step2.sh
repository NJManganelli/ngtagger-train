#!/bin/bash
# Step 2 of the start-radius head (PROPOSAL_start_radius_head.md), as one job for the heavy lane (run by ops/spheavy from
# the frozen copy's root): the head trained on the slim tagger tier out of fold (start_radius_slim.py), its head-level
# check, the pair finder's figure recomputed once with out-of-fold start-radius outputs on the study tier, then the
# tagger run in the folder of run 1 with the two new input sets "trackstart" (cumulative form) and "trackstartq"
# (quantile form), every detector scenario; the earlier trainings there are reused.
#   bash eval_refitq/tagger_sp/start_radius_step2.sh
set -u
PY=${TAGGER_PY:-/Users/nmangane/smartpixels/ngtagger-train/.pixi/envs/default/bin/python}
BASE=/Volumes/WDMac/smartpixels_scratch/tagger_slimtier_prompt
LOG=$HOME/smartpixels/scratch_local/spixbits/logs/start_radius_step2.log
say() { echo "$(date '+%F %T') $*" | tee -a "$LOG"; }
export PYTHONPATH=$PWD/src
slim() { TAGGER_SP_TIER=slim TAGGER_SP_COLLECTION=prompt TAGGER_SP_HEADSET=reference_enlarged SLIMTIER_INVENTORY_DIR=$BASE/inventory \
  $PY -u eval_refitq/tagger_sp/start_radius_slim.py "$@" >> "$LOG" 2>&1; }
say "step 2: start in $PWD"
for step in features train check; do slim $step || { say "slim-tier $step FAILED"; exit 1; }; say "slim-tier $step done"; done
$PY eval_refitq/spixbits/displacement_run.py --script start_radius.py --steps oof >> "$LOG" 2>&1 || { say "study-tier out-of-fold outputs FAILED"; exit 1; }
$PY eval_refitq/spixbits/displacement_run.py --script pair_finder.py --steps analyze >> "$LOG" 2>&1 || { say "pair-finder figure FAILED"; exit 1; }
say "pair-finder figure done"
TAGGER_VARIANTS="baseline track trackmva trackrange trackrangep trackband tracklnr trackstart trackstartq" \
  bash eval_refitq/tagger_sp/run_prompt_quant.sh all implemented_now reference_enlarged
rc=$?
say "tagger run ended rc=$rc"
exit $rc
