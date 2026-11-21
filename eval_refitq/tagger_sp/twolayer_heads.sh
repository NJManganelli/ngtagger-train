#!/bin/bash
# Track heads of the two-layer detector scenarios (AAII, IAAI, IIAA) with the existing recipes, as lane jobs run by
# ops/spheavy from the frozen copy's root (doc-archive/two-layer-track-heads/README.md):
#   bash eval_refitq/tagger_sp/twolayer_heads.sh repro                  the deployed CMSSW heads' recipe re-run for AAAA
#   bash eval_refitq/tagger_sp/twolayer_heads.sh cmssw <mask> ...       the CMSSW reference heads (export_heads.py train,
#                                                                       models) of the masks
#   bash eval_refitq/tagger_sp/twolayer_heads.sh retrained <mask> ...   the per-detector-scenario heads, 20 trials, both
#                                                                       collections (retrain_heads.py)
#   bash eval_refitq/tagger_sp/twolayer_heads.sh start <mask> ...       the start-radius head, step 1, both collections
#                                                                       (start_radius.py train, report)
# Every run: the canon event split by event identity (TAGGER_SP_SPLIT_REFERENCE), outputs under $B only.
set -u
PY=${TAGGER_PY:-/Users/nmangane/smartpixels/ngtagger-train/.pixi/envs/default/bin/python}
B=/Volumes/WDMac/smartpixels_scratch/two_layer_heads
export PYTHONPATH=$PWD/src TAGGER_SP_SPLIT_REFERENCE=$B/split_reference_canon_v5.json NTHREAD=2 JSON_ROOT=/opt/homebrew/include
mkdir -p $B/logs
LOG=$B/logs/heads.log
say() { echo "$(date '+%F %T') $*" | tee -a "$LOG"; }
cmd=${1:?command}; shift
case $cmd in
  repro)
    out=$B/repro_A
    TAGGER_SP_OUT=$out TAGGER_SP_MASKS=AAAA $PY -u eval_refitq/tagger_sp/export_heads.py train --masks AAAA >> "$LOG" 2>&1 \
      || { say "repro train FAILED"; exit 1; }
    TAGGER_SP_OUT=$out TAGGER_SP_MASKS=AAAA HEADS_CMSSW=$B/repro_A_export $PY -u eval_refitq/tagger_sp/export_heads.py models --masks AAAA >> "$LOG" 2>&1 \
      || { say "repro models FAILED"; exit 1; }
    $PY -u - <<'EOF' 2>&1 | tee -a "$LOG"
import filecmp, json
B = "/Volumes/WDMac/smartpixels_scratch/two_layer_heads"
ref = "/Volumes/WDMac/smartpixels_scratch/heads_cmssw"
ok = True
for w in ("prompt", "displaced"):
    same = filecmp.cmp(f"{B}/repro_A/joint_heads/fits/AAAA/{w}/ref_0.json", f"{ref}/work/joint_heads/fits/AAAA/{w}/ref_0.json", shallow=False)
    print(f"repro booster AAAA/{w}: {'identical' if same else 'DIFFERENT'} to the deployed recipe's")
    ok &= same
# a conifer JSON records where and when it was written (config.output_dir, metadata): the model is everything else
for k, v in json.load(open(f"{B}/repro_A_export/models/MANIFEST.json"))["models"].items():
    x, y = json.load(open(f"{B}/repro_A_export/models/{v['file']}")), json.load(open(f"{ref}/models/{v['file']}"))
    for m in (x, y):
        m["config"].pop("output_dir"), m.pop("metadata")
    print(f"repro model {k}: {'identical' if x == y else 'DIFFERENT'} to the staged model (output_dir, metadata aside)")
    ok &= x == y
print("REPRO", "PASS" if ok else "FAIL")
raise SystemExit(0 if ok else 1)
EOF
    exit ${PIPESTATUS[0]}
    ;;
  cmssw)
    out=$B/tracks_extended                  # the extended-collection track caches (shared with "retrained")
    TAGGER_SP_OUT=$out TAGGER_SP_MASKS="$*" $PY -u -c "
import sys; sys.path.insert(0, 'eval_refitq/spixbits'); import retrain_heads as RH; RH.prepare(sys.argv[1:])" "$@" >> "$LOG" 2>&1 \
      || { say "cmssw prepare FAILED"; exit 1; }
    TAGGER_SP_OUT=$out TAGGER_SP_MASKS="$*" $PY -u eval_refitq/tagger_sp/export_heads.py train --masks "$@" >> "$LOG" 2>&1 \
      || { say "cmssw train FAILED"; exit 1; }
    TAGGER_SP_OUT=$out TAGGER_SP_MASKS="$*" HEADS_CMSSW=$B/heads_A_export $PY -u eval_refitq/tagger_sp/export_heads.py models --masks "$@" >> "$LOG" 2>&1 \
      || { say "cmssw models FAILED"; exit 1; }
    say "cmssw heads done: $*"
    ;;
  retrained)
    for coll in extended prompt; do
      env=(TAGGER_SP_OUT=$B/tracks_$coll TAGGER_SP_MASKS="$*" SPIXBITS_OUT_ROOT=$B/spixbits)
      [ $coll = prompt ] && env+=(TAGGER_SP_COLLECTION=prompt)
      env "${env[@]}" $PY -u eval_refitq/spixbits/retrain_heads.py --prepare --masks "$@" --trials 20 >> "$LOG" 2>&1 \
        || { say "retrained $coll FAILED"; exit 1; }
      say "retrained heads done: $coll $*"
    done
    ;;
  start)
    for coll in extended prompt; do
      env=(TAGGER_SP_OUT=$B/tracks_$coll TAGGER_SP_MASKS="$*" SPIXBITS_OUT_ROOT=$B/spixbits)
      [ $coll = prompt ] && env+=(TAGGER_SP_COLLECTION=prompt)
      for step in train report; do
        env "${env[@]}" $PY -u eval_refitq/spixbits/start_radius.py $step --masks "$@" --trials 5 >> "$LOG" 2>&1 \
          || { say "start-radius $coll $step FAILED"; exit 1; }
      done
      say "start-radius head done: $coll $*"
    done
    ;;
  *) echo "unknown command $cmd" >&2; exit 2 ;;
esac
