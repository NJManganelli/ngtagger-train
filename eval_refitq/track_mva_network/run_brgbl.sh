#!/bin/bash
# The _BRGBL runner: one job line at a time (each line a shell command, normally "bash coop_guard.sh script.py args"),
# a copy executes (never edit a runner while it runs):  bash run_brgbl.sh JOBFILE   (marker JOBFILE.DONE at the end)
set -u
cd /Users/nmangane/smartpixels/scratch_local/track_mva_shared_network
while IFS= read -r line; do
  [ -z "$line" ] && continue
  free=$(df -m / | tail -1 | awk '{print $4}')
  if [ "$free" -lt 12288 ]; then echo "$(date +%T) internal disk $free MB < 12288: stop"; exit 1; fi
  echo "$(date +%T) df free $free MB: $line"
  bash -c "$line" || echo "$(date +%T) FAILED: $line"
done < "$1"
echo "$(date +%T) all done"
touch "$1.DONE"
