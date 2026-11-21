#!/bin/bash
# The pilot tagger driver of the quantization scenarios stored simultaneously in the CMSSW nano
# (doc-archive/four-variant-embedding/PLAN.md package 8 and section 5 item 2): the jet inputs of one quantization
# scenario from the pilot's tagger-tier files alone (pilot_override.py: the stored track set, its heads and its reduced
# start-radius head; candidates re-encoded from its tracks), and the small training "candidates + track MVA outputs"
# (candmva), AAAA, three trials. Run by ops/spheavy from the frozen copy's root, with the read allowlist of the plan.
#   bash eval_refitq/tagger_sp/pilot_cmssw.sh PHASE SCENARIO
#     PHASE     freeze (the pilot's file inventory and events, shared by the four scenarios) | build | train | auc | all
#     SCENARIO  notruncfloat | truncfloat | trunc4744 | trunc4444
# PILOT_DIR (default below) holds tier/ (links to the pilot's tagger-tier files in the slim tier's layout), param/
# (the copy of puppi_dxy_lut_prompt.json and nothing else), inventory/ and one output folder per scenario. It links no
# earlier predictions. PILOT_TIER_FILES: the folder of the tagger-tier files themselves (read through the links).
set -u
PHASE=${1:?phase: freeze | build | train | auc | all}
Q=${2:?quantization scenario}
P=${PILOT_DIR:-/Volumes/WDMac/smartpixels_scratch/quant_pilot/tagger}
PY=${TAGGER_PY:-python}
D=$(dirname "$0")
export TAGGER_SP_TIER=slim TAGGER_SP_COLLECTION=prompt TAGGER_SP_CMSSW_SET=$Q TAGGER_SP_CANDIDATES=reencoded
export SLIMTIER_BASE=$P/tier SLIMTIER_DEV_MASKS=AAAA SLIMTIER_INVENTORY_DIR=$P/inventory TAGGER_SP_OUT=$P/$Q
export TAGGER_SP_PARAM_DIR=$P/param START_RADIUS_SLIM_DIR=$P/none
# the read allowlist (pilot_readguard.py): the pilot folder (tagger-tier links, the LUT copy, inventory, outputs), the
# tagger-tier files the links point to, and nothing of the parametrization, the replay or the study tier
export PILOT_READ_ALLOW=$P:${PILOT_TIER_FILES:?the folder of the tagger-tier files of the pilot} PILOT_READ_LOG=$P/$Q/reads_outside.log
G="$D/pilot_readguard.py"
mkdir -p "$P/inventory" "$P/$Q/preds"
run() { echo "== $*"; "$@" || { echo "FAILED: $*"; exit 1; }; }
case $PHASE in freeze|all) [ "$PHASE" = all ] && [ -f "$P/inventory/slim_inventory.json" ] || run $PY -u $G $D/slimtier.py freeze --wait 0 ;; esac
case $PHASE in build|all) run $PY -u $G $D/build.py --mask AAAA --samples ttbar ;; esac
case $PHASE in train|all) run $PY -u $G $D/train.py --mask AAAA --variant candmva --seeds ${TRIAL_SEEDS:-0 1 2} --samples ttbar ;; esac
case $PHASE in auc|all) run $PY -u $D/pilot_auc.py "$P/$Q/preds" $(echo ${TRIAL_SEEDS:-0 1 2} | wc -w) ;; esac
