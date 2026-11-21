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
# TWOLAYER_STUDY_TIER: the two-layer study tier the job reads for the scenarios TWOLAYER_STUDY_TIER_MASKS (default: the
# first production, every two-layer scenario; $B/study_tier_v2 holds AAII / IAAI on the refit tables with their two
# skip-price entries, so there the default is those two and IIAA keeps the first production)
ST=${TWOLAYER_STUDY_TIER:-$B/study_tier}
STM=${TWOLAYER_STUDY_TIER_MASKS:-$([ "$ST" = "$B/study_tier" ] && echo "AAII IAAI IIAA" || echo "AAII IAAI")}
export PYTHONPATH=$PWD/src TAGGER_SP_SPLIT_REFERENCE=$B/split_reference_canon_v5.json NTHREAD=2 JSON_ROOT=/opt/homebrew/include \
  TAGGER_SP_TWO_LAYER_DIR=$ST TAGGER_SP_TWO_LAYER_DIR_MASKS="$STM"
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
    # every file must be in the frozen file set (common.MIN_AGE_S leaves out files younger than 3 minutes): the two-layer
    # production has 13 per scenario (TTbar 1-10, H->tautau 1-3)
    for m in "$@"; do
      n=$($PY -c "import json,sys; print(len(json.load(open(sys.argv[1]))['files']))" $out/cache/manifest_$m.json)
      [ "$n" = "${EXPECT_FILES:-13}" ] || { say "cmssw $m: $n files in the manifest, expected ${EXPECT_FILES:-13}"; exit 1; }
    done
    TAGGER_SP_OUT=$out TAGGER_SP_MASKS="$*" $PY -u eval_refitq/tagger_sp/export_heads.py train --masks "$@" >> "$LOG" 2>&1 \
      || { say "cmssw train FAILED"; exit 1; }
    TAGGER_SP_OUT=$out TAGGER_SP_MASKS="$*" HEADS_CMSSW=$B/heads_A_export $PY -u eval_refitq/tagger_sp/export_heads.py models --masks "$@" >> "$LOG" 2>&1 \
      || { say "cmssw models FAILED"; exit 1; }
    say "cmssw heads done: $*"
    ;;
  retrained)
    for coll in extended prompt; do
      env=(TAGGER_SP_OUT=$B/tracks_$coll TAGGER_SP_MASKS="$*" SPIXBITS_OUT=$B/spixbits)
      [ $coll = prompt ] && env+=(TAGGER_SP_COLLECTION=prompt)
      env "${env[@]}" $PY -u eval_refitq/spixbits/retrain_heads.py --prepare --masks "$@" --trials 20 >> "$LOG" 2>&1 \
        || { say "retrained $coll FAILED"; exit 1; }
      say "retrained heads done: $coll $*"
    done
    ;;
  start)
    for coll in extended prompt; do
      env=(TAGGER_SP_OUT=$B/tracks_$coll TAGGER_SP_MASKS="$*" SPIXBITS_OUT=$B/spixbits)
      [ $coll = prompt ] && env+=(TAGGER_SP_COLLECTION=prompt)
      for step in train report; do
        env "${env[@]}" $PY -u eval_refitq/spixbits/start_radius.py $step --masks "$@" --trials 5 >> "$LOG" 2>&1 \
          || { say "start-radius $coll $step FAILED"; exit 1; }
      done
      say "start-radius head done: $coll $*"
    done
    ;;
  quant)
    # the six track-quality heads at notruncfloat ("unquantized, no cluster limit") and at truncfloat (network float),
    # trunc4444 (4/4/4/4) and trunc4744 (4/7/4/4), prompt collection, the recipe of AAAA / AAAI / IAAA at those points:
    # the replay's per-track scans (ext_scan.py: p2 on the five scan files, p2x / p2z on the further files), then
    # retrain_heads_q.py on the enlarged sample (version p2x, 20 trials, the best by validation information) and
    # heads_q_eval.py. The replay reads the scenario's study-tier files; the scenario-independent caches of the study
    # (payload copies, link tables, network residuals) are linked from its folder, the deployed CMSSW heads of the
    # scenario come from cmssw (heads_A_export).
    S=$B/spixbits
    OLD=$HOME/smartpixels/scratch_local/spixbits
    mkdir -p $S/cache/heads/SmartPixels $S/logs
    for f in payload link_tables.json link_fit_clusters.npz network_residuals.npz checksums.json; do ln -sfn $OLD/cache/$f $S/cache/$f; done
    for f in MANIFEST.json SPEC.md; do ln -sfn $OLD/cache/heads/$f $S/cache/heads/$f; done
    for m in AAAA AAAI IAAA; do ln -sfn $OLD/cache/heads/SmartPixels/$m $S/cache/heads/SmartPixels/$m; done
    for m in "$@"; do rm -rf $S/cache/heads/SmartPixels/$m; cp -R $B/heads_A_export/models/SmartPixels/$m $S/cache/heads/SmartPixels/$m; done
    Q=$S/heads_retrained_per_quantization_prompt_enlarged
    mkdir -p $Q
    [ -f $Q/event_split.npz ] || cp $OLD/heads_retrained_per_quantization_prompt_enlarged/event_split.npz $Q/event_split.npz
    for m in "$@"; do                      # the replay reads every scenario of the job from WPC_CANON
      case " $STM " in *" $m "*) ;; *) say "quant: $m is not read from $ST"; exit 1 ;; esac
    done
    export SPIXBITS_OUT=$S SPIXBITS_EXT_ROOT=$B/scans WPC_CANON=$ST
    # AAII / IAAI on the refit tables with their two skip-price bins: the replay reads the same cut file
    [ "$ST" != "$B/study_tier" ] && export SPIXBITS_CUT_FILE=$B/payload_v2/wpc_cuts_c1b_v2.json
    points="implemented_now network_float alloc_4444 up_y_7b"
    SPIXBITS_EXT_ONLY="$points" $PY -u eval_refitq/spixbits/ext_scan.py supervise --version p2 --workers 3 --files 5 7 8 9 10 --scen "$@" >> "$LOG" 2>&1 \
      || { say "quant scan p2 FAILED"; exit 1; }
    $PY -u eval_refitq/spixbits/ext_scan.py supervise --version p2x --workers 3 --files 1 2 3 101 102 103 --scen "$@" >> "$LOG" 2>&1 \
      || { say "quant scan p2x FAILED"; exit 1; }
    SPIXBITS_EXT_ONLY=up_y_7b $PY -u eval_refitq/spixbits/ext_scan.py supervise --version p2z --workers 3 --files 1 2 3 101 102 103 --scen "$@" >> "$LOG" 2>&1 \
      || { say "quant scan p2z FAILED"; exit 1; }
    for m in "$@"; do
      for step in "retrain_heads_q.py one --trials 20" "heads_q_eval.py one"; do
        SPIXBITS_Q_VERSION=p2x SPIXBITS_Q_ROOT=$Q SPIXBITS_ABSENT_FILES="104 105 107 108" \
          $PY -u eval_refitq/spixbits/$step --scen $m --allocs network_float alloc_4444 up_y_7b >> "$LOG" 2>&1 \
          || { say "quant $step $m FAILED"; exit 1; }
      done
    done
    say "quant heads done: $*"
    ;;
  eval)
    # the head quality beside AAAA / AAAI / IAAA (their existing models, read only), on every test event of each recipe
    # and on the test events of the files the two-layer production has (H->tautau 4, 5, 7, 8 left out)
    R=$B/results
    mkdir -p $R
    $PY -u eval_refitq/tagger_sp/twolayer_eval.py --kind cmssw --masks AAAA AAAI IAAA "$@" --out $R/heads_cmssw_quality.json >> "$LOG" 2>&1 \
      || { say "eval cmssw FAILED"; exit 1; }
    for coll in extended prompt; do
      env=(TAGGER_SP_OUT=$B/tracks_$coll)
      [ $coll = prompt ] && env+=(TAGGER_SP_COLLECTION=prompt)
      env "${env[@]}" $PY -u eval_refitq/tagger_sp/twolayer_eval.py --kind retrained --masks AAAA AAAI IAAA "$@" \
        --out $R/heads_retrained_quality_$coll.json >> "$LOG" 2>&1 || { say "eval retrained $coll FAILED"; exit 1; }
      old=/Volumes/WDMac/smartpixels_scratch/tagger_v5$([ $coll = prompt ] && echo _prompt/heads_input)
      envo=(TAGGER_SP_OUT=$old SPIXBITS_OUT=$B/spixbits_existing)
      [ $coll = prompt ] && envo+=(TAGGER_SP_COLLECTION=prompt)
      # the existing start-radius heads: their report re-run on all their test events (must equal the published one),
      # then on the common test events
      env "${envo[@]}" $PY -u eval_refitq/spixbits/start_radius.py report --masks AAAA AAAI IAAA >> "$LOG" 2>&1 \
        || { say "start-radius existing report $coll FAILED"; exit 1; }
      mv $B/spixbits_existing/start_radius/$coll/report.json $R/start_radius_existing_all_$coll.json
      env "${envo[@]}" SPIXBITS_EVAL_EXCLUDE="htt:4 htt:5 htt:7 htt:8" $PY -u eval_refitq/spixbits/start_radius.py report --masks AAAA AAAI IAAA >> "$LOG" 2>&1 \
        || { say "start-radius existing common report $coll FAILED"; exit 1; }
      mv $B/spixbits_existing/start_radius/$coll/report.json $R/start_radius_existing_common_$coll.json
    done
    say "eval done: $*"
    ;;
  skiprows|skipfit|skipcheck)
    # payload v2's skip-price bins of AAII / IAAI (doc-archive/two-layer-track-heads/PLAN_payload_v2.md): one lane job
    # per fit file (skiprows N), then the fit, then the check on files 4 and 6
    sub=${cmd#skip}
    extra=(); [ $sub = rows ] && extra=(--files "$@"); [ $sub = check ] && extra=(--files 4 6)
    WPC_CANON=$ST $PY -u eval_refitq/replay/twolayer_skip.py $sub --out $B/payload_v2 ${extra[@]+"${extra[@]}"} >> "$LOG" 2>&1 \
      || { say "skip $sub $* FAILED"; exit 1; }
    say "skip $sub done: $*"
    ;;
  *) echo "unknown command $cmd" >&2; exit 2 ;;
esac
