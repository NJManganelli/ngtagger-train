#!/bin/bash
# Driver of the fourth tagger input set ("candidates + track MVA outputs"): one lane job per point
# (fourth_set_point.sh), in the order given; started with nohup from the repository root, NOT itself a lane job.
#   eval_refitq/tagger_sp/fourth_set.sh POINT...     POINT = reference | a quantization scenario
# A finished point (its summary holds the input set candmva for AAAA) is skipped. Stops at the first failure (no blind
# retries: a failed point is looked at), below 12 GB on the internal disk, or when a tagger training has no kept trial.
set -u
REPO=$(cd "$(dirname "$0")/../.." && pwd)
MAIN=$HOME/smartpixels/ngtagger-train
PY=$MAIN/.pixi/envs/default/bin/python
BASE=/Volumes/WDMac/smartpixels_scratch/tagger_slimtier_prompt
LOG=$HOME/smartpixels/scratch_local/spixbits/logs/fourth_set_driver.log
say() { echo "$(date '+%F %T') $*" >> "$LOG"; }
say "fourth set: start (${#} points: $*) from $REPO at $(git -C "$REPO" rev-parse --short HEAD)"
for Q in "$@"; do
  DIR=$([ "$Q" = reference ] && echo implemented_now_refheads_enlarged || echo "${Q}_qheads_enlarged_reencoded")
  if $PY -c "import json,sys; sys.exit(0 if 'candmva@AAAA' in json.load(open('$BASE/$DIR/results_ttbar/summary.json'))['cells'] else 1)" 2>/dev/null; then
    say "$Q: done before, skipped"; continue
  fi
  until [ -d /Volumes/WDMac/smartpixels_scratch ] && [ -d /Volumes/NJM256GBSD/smartpixels ]; do say "waiting for WDMac and the SD card"; sleep 300; done
  FREE=$(df -g "$HOME" | awk 'NR==2 {print $4}')
  if [ "$FREE" -lt 12 ]; then say "STOP: internal disk $FREE GB free, below the 12 GB rule"; exit 4; fi
  [ "$FREE" -lt 15 ] && say "WARNING: internal disk $FREE GB free (below 15)"
  if docker ps > /dev/null 2>&1; then DOCK=""; DSAY="normal Docker check"; else DOCK="--no-docker-check"; DSAY="--no-docker-check (Docker not running)"; fi
  say "$Q: start, $DSAY, internal disk $FREE GB free"
  "$MAIN/ops/spheavy" run --name "tagger-fourth-set-$Q" --kind tagger --frozen $DOCK --repo "$REPO" --python "$PY" --tree eval_refitq --on-busy wait \
    --prereg "Fourth set of tagger inputs, 'candidates + track MVA outputs' (candidates + the six track-quality head outputs + start-radius low / median / high, no raw track quantities), point $Q, prompt collection, slim tagger tier. The start-radius head is the REDUCED form (no per-surface inputs: the parametrization emulates none), trained out of fold on the slim tier on the point's own tracks; the reference uses the same form and, once, the full step-2 head. Same trial policy; read at the 10 % and 1 % light-jet fake rate against the point's 'candidates only' and '+ track quantities and track-quality heads', paired on the same test events. No prior claim on the size; equal to 'candidates only' or to the third set within errors are both legitimate outcomes. A training with fewer than three kept trials is not quoted. Angles are placeholders." \
    -- bash eval_refitq/tagger_sp/fourth_set_point.sh "$Q" >> "$BASE/lane_fourth_set_$Q.log" 2>&1
  rc=$?
  say "$Q: lane exit $rc"
  if [ $rc -ne 0 ]; then say "STOP: $Q failed (exit $rc)"; exit $rc; fi
done
say "fourth set: all points done"
