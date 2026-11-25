#!/bin/bash
# Sequential, light extraction over the study-tier nanos; retries when WDMac drops out.
export OMP_NUM_THREADS=2
PY=~/smartpixels/ngtagger-train/.pixi/envs/default/bin/python
cd ~/smartpixels/scratch_local/l1flow/flow
V5=/Volumes/WDMac/smartpixels_scratch/canon_v5
V4=/Volumes/WDMac/smartpixels_scratch/canon_v4
jobs=()
for m in AAAA AAAI IAAA; do for f in 01 02 03 04 05 06 07 08 09 10; do jobs+=("$V5/spstudy_${m}_f${f}_100ev.root ${m}_ttbar_f${f}"); done; done
for f in 01 02 03 04 05 06 07 08 09 10; do jobs+=("$V4/spstudy_IIII_f${f}_100ev.root IIII_ttbar_f${f}"); done
for m in AAAA AAAI IAAA; do for f in $(ls $V5/htt | grep "spstudy_${m}_htt" | sed -E 's/.*_f([0-9]+)\.root/\1/'); do jobs+=("$V5/htt/spstudy_${m}_htt_f${f}.root ${m}_htt_f${f}"); done; done
for p in $(ls $V4/htt 2>/dev/null | grep IIII); do f=$(echo $p | sed -E 's/.*_f([0-9]+)\.root/\1/'); jobs+=("$V4/htt/$p IIII_htt_f${f}"); done
for j in "${jobs[@]}"; do
  set -- $j
  for try in 1 2 3 4 5 6; do
    if [ -f "tp_tables/$2.npz" ]; then break; fi
    if [ ! -f "$1" ]; then echo "missing $1 (try $try)"; sleep 60; continue; fi
    $PY extract_tp.py "$1" "$2" && break
    echo "failed $2 try $try"; sleep 60
  done
done
echo DONE
