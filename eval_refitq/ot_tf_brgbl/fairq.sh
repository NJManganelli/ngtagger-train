#!/bin/bash
# Queue my lane jobs one after another so the lane alternates with the other agents:
#  - never enter while another agent's lane job is waiting (a lane_run.sh without a running run_guarded.py child);
#  - when the track-quality network agent's driver last yielded to my jobs (its drive.log ends in "yielding"),
#    wait until it has started its next job ("job N:" after the yield) before entering.
#   bash fairq.sh <log> <script.py> [<log> <script.py> ...]
LR=/Users/nmangane/smartpixels/ngtagger-train-brgbl/eval_refitq/br_gbl/lane_run.sh
TQ=/Users/nmangane/smartpixels/scratch_local/ot_tf_tq_net/logs/drive.log
others_waiting() {
  for p in $(pgrep -f "lane_run.sh"); do
    args=$(ps -o args= -p $p 2>/dev/null)
    case "$args" in *ot_tf_brgbl*|"") continue ;; esac
    pgrep -P $p -f run_guarded.py >/dev/null 2>&1 || return 0
  done
  return 1
}
tq_yielded() { [ -f $TQ ] && tail -1 $TQ | grep -q "yielding to waiting lane jobs"; }
while [ $# -ge 2 ]; do
  log=$1; script=$2; shift 2
  t0=$(date +%s)
  while others_waiting || { tq_yielded && [ $(( $(date +%s) - t0 )) -lt 2400 ]; }; do sleep 5; done
  free_mb=$(df -m / | tail -1 | awk '{print $4}')
  if [ "$free_mb" -lt 12800 ]; then        # 12.5 GB (12,800 MB): stop and ask before any further job
    echo "$(date '+%H:%M:%S') fairq: STOP, only $free_mb MB free on / (floor 12.5 GB); $script and later not run" >> "$log"
    exit 3
  fi
  echo "$(date '+%H:%M:%S') fairq: queue $script ($free_mb MB free)" >> "$log"
  bash $LR "$log" "$script"
  echo "$(date '+%H:%M:%S') fairq: $script exit $?" >> "$log"
  sleep 30                                  # give a waiting agent the next turn
done
