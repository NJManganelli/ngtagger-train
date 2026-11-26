#!/bin/bash
# Run lane jobs one after another, yielding between them: before each job, every OTHER agent's lane_run.sh that is
# waiting or running at that moment is let through first (we wait until those PIDs have exited), then ours is queued.
#   bash drive.sh <queue file>     (one lane job per line: "<log name>|<step>|<step>|...")
# A line is read when it is reached, so the queue can be extended while the driver runs (append only).
D=/Users/nmangane/smartpixels/scratch_local/ot_tf_tq_net
Q=$1
n=0
while true; do
  n=$((n + 1))
  line=$(sed -n "${n}p" "$Q")
  [ -z "$line" ] && break
  foreign=$(ps -axo pid=,command= | grep "br_gbl/lane_run.sh" | grep -v grep | grep -v "ot_tf_tq_net" | awk '{print $1}')
  if [ -n "$foreign" ]; then
    echo "$(date '+%H:%M:%S') yielding to waiting lane jobs: $(echo $foreign | tr '\n' ' ')" >> $D/logs/drive.log
    for p in $foreign; do while ps -p $p > /dev/null 2>&1; do sleep 2; done; done
  fi
  free=$(df -m / | tail -1 | awk '{print $4}')
  if [ "$free" -lt 12800 ]; then
    echo "$(date '+%H:%M:%S') internal disk ${free} MB free < 12.5 GB: stopping before job $n (ask the coordinator)" >> $D/logs/drive.log
    exit 1
  fi
  IFS='|' read -r -a parts <<< "$line"
  name=${parts[0]}
  echo "$(date '+%H:%M:%S') job $n: $line" >> $D/logs/drive.log
  bash $D/lane.sh "$name" "${parts[@]:1}" || { echo "$(date "+%H:%M:%S") job $n FAILED: stopping" >> $D/logs/drive.log; exit 1; }
done
echo "$(date '+%H:%M:%S') queue done ($Q)" >> $D/logs/drive.log
