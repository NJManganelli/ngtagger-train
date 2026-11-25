#!/bin/bash
# Out-of-fold trainings of proof of concept (a), frozen configuration (after development on fold-0 validation).
# Two streams in parallel, 4 threads each; every process peaks below 1.5 GB resident (dry run: load 0.56 GB, fc
# training 1.3-1.46 GB max RSS including ~0.4 GB of mapped libraries).
cd "$(dirname "$0")"
PY=~/smartpixels/ngtagger-train/.pixi/envs/default/bin/python
run() { $PY train_track.py --variant "$1" --scenario "$2" --fold "$3" --threads 4 > "logs/oof_$1_$2_f$3.log" 2>&1
        echo "$(date +%H:%M:%S) $1 $2 f$3 rc=$? $(tail -1 logs/oof_$1_$2_f$3.log)"; }
streamA() { for s in AAAA AAAI; do for f in 0 1 2 3; do run fc $s $f; done; done; }
streamB() { for f in 0 1 2 3; do run fc IAAA $f; done
            for f in 0 1 2 3; do run floor AAAA $f; done
            for s in AAAA AAAI IAAA; do for f in 0 1 2 3; do run refit $s $f; done; done
            for f in 0 1 2 3; do run fcref AAAA $f; done; }
streamA > logs/streamA.log 2>&1 &
streamB > logs/streamB.log 2>&1 &
wait
echo "ALL DONE $(date +%H:%M:%S)"
