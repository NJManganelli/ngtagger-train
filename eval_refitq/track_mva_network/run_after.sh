#!/bin/bash
# Wait for a marker file, then run a job file with run_cmds.sh (one job at a time, each under the guard).
#   bash run_after.sh MARKER JOBFILE
set -u
cd "$(dirname "$0")"
until [ -e "$1" ]; do sleep 20; done
exec bash run_cmds_frozenF.sh "$2"
