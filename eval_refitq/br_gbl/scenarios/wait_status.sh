#!/bin/zsh
# Wait up to ~170 s; return early on a failure; print one status line.
S=/Volumes/WDMac/smartpixels_scratch/direct_regression_bdt/scenarios
n0=$(ls -d $S/BRGBL_*/logs/done 2>/dev/null | wc -l | tr -d ' ')
for i in $(seq 1 34); do
  ls $S/BRGBL_*/logs/failed > /dev/null 2>&1 && break
  grep -q FAILED $S/logs/tracks.log 2>/dev/null && break
  n=$(ls -d $S/BRGBL_*/logs/done 2>/dev/null | wc -l | tr -d ' ')
  [ $n -gt $n0 ] && break
  [ -f $S/logs/all.done ] && [ -f $S/logs/tracks.done ] && break
  sleep 5
done
n=$(ls -d $S/BRGBL_*/logs/done 2>/dev/null | wc -l | tr -d ' ')
cur=$(pgrep -fl "run_scen.sh" | awk '{print $4, $5}' | head -1)
last=$(grep guarded $(ls -t $S/BRGBL_*/logs/run.log | head -1) | tail -1 | awk -F"|" "{print \$1 \$5}" | cut -c1-110)
tr=$(ls -d $S/BRGBL_*/tracks_BRGBL/*/meta_all.json 2>/dev/null | wc -l | tr -d ' ')
mv=$(ls $S/BRGBL_*/mva_BRGBL/test_rows_BRGBL.npz 2>/dev/null | wc -l | tr -d " ")
echo "$(date +%H:%M) done $n/16 tracks $tr trees $mv | now: $cur | last: $last | failed: $(ls $S/BRGBL_*/logs/failed 2>/dev/null | wc -l | tr -d ' ') | disk $(df -h /Volumes/WDMac | tail -1 | awk '{print $4}')"
