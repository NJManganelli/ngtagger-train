#!/bin/zsh
# v2 training queue: $1 = barrel|disc. Equal budget within a region (barrel: all 1.86M consistent-label train clusters x 8
# epochs; disc ID1-4: 2M x 6 epochs). Logs + models on WDMac cluster_cnn_v2/.
cd "$(dirname "$0")"
PY=../../.pixi/envs/default/bin/python
L=/Volumes/WDMac/smartpixels_scratch/cluster_cnn_v2/logs; mkdir -p $L
if [[ $1 == barrel ]]; then
  B="--region barrel --epochs 8"
  Q=("--inputs base --head magsign" "--inputs pos --head gnll" "--inputs orientside --head gnll" "--inputs canon --head gnll"
     "--inputs orient --head gnll" "--inputs base --head gnll" "--inputs pos --head huber" "--inputs pos --head mdn"
     "--layers 1 --inputs pos --head gnll" "--layers 2,3,4 --inputs pos --head gnll" "--inputs pos --head gnll --qenc"
     "--inputs pos --head gnll --target cot")
else
  B="--region disc --epochs 6 --ntrain 2000000"
  Q=("--inputs base --head magsign" "--inputs pos --head gnll" "--inputs orientside --head gnll" "--inputs canon --head gnll"
     "--inputs orient --head gnll" "--inputs base --head gnll" "--inputs pos --head huber")
fi
for args in $Q; do
  n=$(echo "$1 $args" | tr ' -' '__')
  df -g / | awk 'NR==2 && $4 < 10 {print "DISK LOW"; exit 1}' || exit 1
  echo "=== $args $(date)"
  $PY v2_train.py ${=B} ${=args} > $L/$n.log 2>&1
  grep -E '"epoch": [0-9]+' $L/$n.log | tail -1; tail -1 $L/$n.log
done
echo "=== queue $1 done $(date)"
