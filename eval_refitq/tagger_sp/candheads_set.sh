#!/bin/bash
# Driver of the input set "candidates + track-quality heads" (candheads): one lane job per point (candheads_point.sh),
# in the order given; started with nohup from the repository root, NOT itself a lane job.
#   eval_refitq/tagger_sp/candheads_set.sh POINT...     POINT = reference | a quantization scenario
# A finished point (its summary holds candheads for AAAA) is skipped; a point without the fourth set is refused (its jet
# inputs would have to be rebuilt). Stops at the first failure (no blind retries) or below 12 GB on the internal disk.
set -u
REPO=$(cd "$(dirname "$0")/../.." && pwd)
MAIN=$HOME/smartpixels/ngtagger-train
PY=$MAIN/.pixi/envs/default/bin/python
BASE=/Volumes/WDMac/smartpixels_scratch/tagger_slimtier_prompt
LOG=$HOME/smartpixels/scratch_local/spixbits/logs/candheads_set_driver.log
say() { echo "$(date '+%F %T') $*" >> "$LOG"; }
has() { $PY -c "import json,sys; sys.exit(0 if '$1@AAAA' in json.load(open('$BASE/$DIR/results_ttbar/summary.json'))['cells'] else 1)" 2>/dev/null; }
say "candidates + track-quality heads: start (${#} points: $*) from $REPO at $(git -C "$REPO" rev-parse --short HEAD)"
for Q in "$@"; do
  DIR=$([ "$Q" = reference ] && echo implemented_now_refheads_enlarged || echo "${Q}_qheads_enlarged_reencoded")
  until [ -d /Volumes/WDMac/smartpixels_scratch ] && [ -d /Volumes/NJM256GBSD/smartpixels ]; do say "waiting for WDMac and the SD card"; sleep 300; done
  if has candheads; then say "$Q: done before, skipped"; continue; fi
  if ! has candmva; then say "STOP: $Q has no fourth set yet (run fourth_set.sh first)"; exit 5; fi
  FREE=$(df -g "$HOME" | awk 'NR==2 {print $4}')
  if [ "$FREE" -lt 12 ]; then say "STOP: internal disk $FREE GB free, below the 12 GB rule"; exit 4; fi
  [ "$FREE" -lt 15 ] && say "WARNING: internal disk $FREE GB free (below 15)"
  if docker ps > /dev/null 2>&1; then DOCK=""; DSAY="normal Docker check"; else DOCK="--no-docker-check"; DSAY="--no-docker-check (Docker not running)"; fi
  say "$Q: start, $DSAY, internal disk $FREE GB free"
  "$MAIN/ops/spheavy" run --name "tagger-candheads-$Q" --kind tagger --frozen $DOCK --repo "$REPO" --python "$PY" --tree eval_refitq --on-busy wait \
    --prereg "Input set 'candidates + track-quality heads' (candidates + the six track-quality head outputs only: no raw track quantities, no start-radius outputs), point $Q, prompt collection, slim tagger tier, from the stored jet inputs. Purpose: isolate the start-radius head (fourth set minus this set), the track-quality heads alone (this set minus candidates only) and the raw track quantities (third set minus this set), paired on the same test events at the 10 % and 1 % light-jet fake rate. Same trial policy. No prior claim on any of the three; zero within errors is a legitimate outcome for each. A training with fewer than three kept trials is not quoted. Angles are placeholders." \
    -- bash eval_refitq/tagger_sp/candheads_point.sh "$Q" >> "$BASE/lane_candheads_$Q.log" 2>&1
  rc=$?
  say "$Q: lane exit $rc"
  if [ $rc -ne 0 ]; then say "STOP: $Q failed (exit $rc)"; exit $rc; fi
done
say "candidates + track-quality heads: all points done"
