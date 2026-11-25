#!/bin/zsh
# One (angle scenario, quantization scenario) of the BR-GBL sweep on AAAA (doc-archive/br-gbl/ANGLE_QUANT_PLAN.md):
# tables, candidates, then per ranker size (50 trees x depth 3 and x depth 4) three trials (seeds 1, 2, 3) through the
# whole chain to the validation metric; the kept trial; the kept trial on the test sets; non-kept trials' large
# intermediate files removed. Every job through the shared guard; every step skipped when its output exists.
#   scenarios/run_scen.sh <quant> <angle> [check]
Q=$1; A=$2; CHK=$3
cd /Users/nmangane/smartpixels/scratch_local/direct_regression_bdt
export DRB_SPLIT=mixed DRB_QUANT=$Q DRB_ANGLE=$A
unset DRB_DISC_BITS DRB_FU5_FULL DRB_FU5_BE DRB_STEP2_FULL
ROOT=/Volumes/WDMac/smartpixels_scratch/direct_regression_bdt/scenarios
if [ $Q = notruncfloat ]; then CAP=none; elif [ $A = both-angles -o $A = bending-only ]; then CAP=pt; else CAP=random; fi
export DRB_SCEN_OUT=$ROOT/BRGBL_AAAA_${A}_${Q}
export DRB_SCEN_TABLES=$ROOT/tables_AAAA_${Q}_cap-${CAP}
mkdir -p $DRB_SCEN_OUT/logs $DRB_SCEN_OUT/eval $DRB_SCEN_OUT/tables $DRB_SCEN_TABLES
O=$DRB_SCEN_OUT
L=$O/logs/run.log
PY=/Users/nmangane/smartpixels/ngtagger-train/.pixi/envs/default/bin/python
G="scenarios/gr.sh $L"
die() { echo "FAILED $* $(date)" >> $L; echo "FAILED $*" > $O/logs/failed; exit 1; }
# an output counts only if it loads (a job killed while writing leaves a truncated file)
ok() { [[ $1 == *.ubj ]] && { [ -s $1 ]; return; }; [ -f $1 ] && $PY -c "import sys, json, numpy; f = sys.argv[1]; json.load(open(f)) if f.endswith('.json') else numpy.load(f).files" $1 > /dev/null 2>&1; }
echo "start $Q $A cap $CAP $(date)" >> $L
FILES=(ttbar:1 ttbar:2 ttbar:3 ttbar:5 ttbar:7 ttbar:8 ttbar:9 ttbar:10 htt:1 htt:2 htt:3 htt:4 htt:5)
for sf in $FILES; do s=${sf%%:*}; f=${sf##*:}; nn=$(printf %02d $f)
  ok $DRB_SCEN_TABLES/${s}_f${nn}.npz || $=G scenarios/build_table.py $s $f || die table $s $f
done
for sf in $FILES; do s=${sf%%:*}; f=${sf##*:}; nn=$(printf %02d $f)
  ok $O/tables/cand_${s}_f${nn}.npz || $=G scenarios/build_cand.py $s $f || die cand $s $f
done
for D in 4 3; do
  for T in out outs2 outs3; do
    N=rkmx_${T}_d${D}_n50; R=${N}c
    ok $O/eval/sval_${R}.json && continue
    ok $O/models/${N}_ID4.ubj || $=G scenarios/rank.py train --variant $T --depth $D --trees 50 || die train $R
    ok $O/eval/sel_${R}_htt_f05.npz || $=G scenarios/rank.py resel --name $N --caps 64,32,8,4,64,32,8,4 --out $R || die resel $R
    ok $O/eval/step1_${R}_g_htt_f05.npz || $=G scenarios/partb.py step1 --ranker $R --s1 gbl || die step1 $R
    ok $O/eval/partb_pairs_${R}_g.npz || $=G scenarios/partb.py pairs --ranker $R --s1 gbl || die pairs $R
    ok $O/eval/partb_windows_${R}_g.json || $=G scenarios/partb.py window --ranker $R --s1 gbl || die window $R
    ok $O/tables/cand2_${R}_g_htt_f05.npz || $=G scenarios/partb.py cands --ranker $R --s1 gbl || die cands $R
    ok $O/eval/partb_choice_${R}_g_slots8-4-8-4_val.npz || $=G scenarios/partb.py step2 --ranker $R --slots 8,4,8,4 --on val --s1 gbl || die step2 $R
    for S in val val_htt; do
      ok $O/eval/pcond_choice_${R}_g_slots8-4-8-4_${S}.npz || $=G scenarios/seval.py choice --ranker $R --on $S || die choice $R $S
    done
    if [ "$CHK" = check -a $T = out ]; then        # the reference reproduces the reported chain
      for S in test test_htt; do
        ok $O/eval/pcond_choice_${R}_g_slots8-4-8-4_${S}.npz || $=G scenarios/seval.py choice --ranker $R --on $S || die choice $R $S
      done
      $=G scenarios/seval.py check --ranker $R --against-ranker rkmx_out_d${D}_n50c || die check $R
    fi
    ok $O/eval/scomb_${R}_val.npz || $=G scenarios/seval.py combos --ranker $R --set val || die combos $R val
    ok $O/eval/sval_${R}.json || $=G scenarios/seval.py val --ranker $R || die val $R
  done
  ok $O/eval/spick_d${D}.json || $=G scenarios/seval.py pick --size d$D || die pick d$D
  K=$($PY -c "import json;print(json.load(open('$O/eval/spick_d${D}.json'))['kept_ranker'])")
  for S in test test_htt; do
    ok $O/eval/pcond_choice_${K}_g_slots8-4-8-4_${S}.npz || $=G scenarios/seval.py choice --ranker $K --on $S || die choice $K $S
  done
  ok $O/eval/scomb_${K}_test.npz || $=G scenarios/seval.py combos --ranker $K --set test || die combos $K test
  ok $O/eval/stest_d${D}.npz || $=G scenarios/seval.py test --size d$D || die test d$D
  for T in out outs2 outs3; do                     # non-kept trials: drop the large intermediate files (created here)
    R=rkmx_${T}_d${D}_n50c
    [ $R = $K ] && continue
    rm -f $O/tables/cand2_${R}_g_*.npz $O/eval/step1_${R}_g_*.npz $O/eval/scomb_${R}_val.npz $O/eval/partb_pairs_${R}_g.npz
  done
done
date > $O/logs/done
echo "done $Q $A $(date)" >> $L
