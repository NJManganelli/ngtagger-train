#!/bin/bash
# standard_inputs.py over the common files of the six detector scenarios (TTbar 1, 2, 3, 5, 7-10; H->tautau 1-3), three
# light processes side by side (about 0.8 GB each), each study tier with the replay settings the two-layer heads used.
#   bash eval_refitq/spixbits/standard_inputs.sh OUTDIR
set -u
cd "$(dirname "$0")/../.."
PY=${TAGGER_PY:-/Users/nmangane/smartpixels/ngtagger-train/.pixi/envs/default/bin/python}
OUT=$1
B=/Volumes/WDMac/smartpixels_scratch/two_layer_heads
FILES="1 2 3 5 7 8 9 10 101 102 103"
mkdir -p "$OUT/logs"
export PYTHONPATH=$PWD/src SPIXBITS_EXT_VERSION=p2x NTHREAD=2
env_of() {
  case $1 in
    AAAA|AAAI|IAAA) echo "WPC_CANON=/Volumes/WDMac/smartpixels_scratch/canon_v5" ;;
    AAII|IAAI) echo "WPC_CANON=$B/study_tier_v2 SPIXBITS_OUT=$B/spixbits SPIXBITS_CUT_FILE=$B/payload_v2/wpc_cuts_c1b_v2.json" ;;
    IIAA) echo "WPC_CANON=$B/study_tier SPIXBITS_OUT=$B/spixbits" ;;
  esac
}
lane() {
  for s in "$@"; do
    echo "$(date '+%F %T') start $s" >> "$OUT/logs/$1.log"
    env $(env_of "$s") "$PY" -u eval_refitq/spixbits/standard_inputs.py --scen "$s" --files $FILES --out "$OUT" >> "$OUT/logs/$1.log" 2>&1 \
      || { echo "$(date '+%F %T') FAILED $s" >> "$OUT/logs/$1.log"; return 1; }
    echo "$(date '+%F %T') done: $s" >> "$OUT/logs/$1.log"
  done
}
lane AAAA AAII &
lane AAAI IAAI &
lane IAAA IIAA &
wait
echo "$(date '+%F %T') all done" >> "$OUT/logs/all.log"
