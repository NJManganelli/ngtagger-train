#!/bin/bash
# LEGACY (2026-09-28): built for cnn_nano_v2, whose angles come from the REJECTED factorised CNN (and its sign-fold treatment); kept only to reproduce the interim CNN-era results. Not repointed to the emu nanos: redo study 20 / the refit calibration on the emulator nanos with run_study20.sh after the user's sign-off.
# Study 20 (refit-update projection) on the 1000-event PU200 ttbar CNN-angle nanos (cnn_nano_v2,
# unified cluster schema; cluster angles = the cluster CNN, sigma = static LUT). Copy of
# run_study20.sh; the itot_tp / v3 results (refit_study20_{cal,prod}_*) are the payload-angle
# reference and are NOT touched: everything here writes refit_study20_cnn_*.
#   bash run_study20_cnn.sh <mask> <cal|prod>   one activeSP mask, one covariance model
#   bash run_study20_cnn.sh all                 all 15 masks: calibrated first, then producer
#   CAL_JSON=<json> TAG=<name> FOLD=0 bash run_study20_cnn.sh AAAA cal
#                                               an alternative calibration (angle-option comparison),
#                                               written to refit_study20_cnn_<TAG>_AAAA
# CALIBRATED MODEL = refit_calibration_v4_cnn.json (hybrid seed + tkLayout x1 + R tables; the file's
# angle R is the plain LUT) run through refit_calibration_cnn/omnibus_signfold.py, which SIGN-FOLDS
# the CNN angles (m' = sign(prediction)|m|, per-layer folded sigma from angle_fold_v4_cnn.json):
# the angle treatment chosen on the AAAA comparison, which the v3 file format cannot express.
# FOLD=0 runs the plain omnibus instead (Gaussian with the LUT sigma = what the JSON alone says).
# The replay gate always replays the producer's AAAA refit (the only refit table in the nanos).
set -u
export OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=4 MKL_NUM_THREADS=4
cd /Users/nmangane/smartpixels/ngtagger-train
PY=.pixi/envs/default/bin/python
S=eval_refitq/combinatorics
D=/Volumes/WDMac/smartpixels_scratch/cnn_nano_v2
GEO=/Users/nmangane/smartpixels/cmssw/work/otstub_arm/spix_module_geometry_D121.json
CAL=${CAL_JSON:-$S/results/refit_calibration_cnn/refit_calibration_v4_cnn.json}
TAG=${TAG:-cal}
FOLD=${FOLD:-1}
MASKS="AAAA AAAI AAIA AIAA IAAA AAII AIAI AIIA IAAI IAIA IIAA AIII IAII IIAI IIIA"
one() {
  local mask=$1 model=$2 tag=$2
  [ "$model" = cal ] && tag=$TAG
  local out=$S/results/refit_study20_cnn_${tag}_$mask
  local extra=()
  [ "$model" = cal ] && extra=(--refit-calibration "$CAL")
  mkdir -p "$out"
  local prog=$S/spix_combinatorics_omnibus.py
  [ "$model" = cal ] && [ "$FOLD" = 1 ] && prog=$S/results/refit_calibration_cnn/omnibus_signfold.py
  $PY -u $prog -i $D/itot_cnn_f01_100ev.root --only "informed projection" \
      --geometry $GEO --proj-inputs "$D/itot_cnn_f*_100ev.root" \
      --refit-mask "$mask" -o "$out" ${extra[@]+"${extra[@]}"} > "$out/run.log" 2>&1
  echo "[$(date +%H:%M)] $tag $mask rc=$?"
}
if [ "${1:-}" = all ]; then
  for m in $MASKS; do [ -s $S/results/refit_study20_cnn_${TAG}_$m/spix_ot_refit_projection_$m.pdf ] || one $m cal; done
  for m in $MASKS; do [ -s $S/results/refit_study20_cnn_prod_$m/spix_ot_refit_projection_$m.pdf ] || one $m prod; done
else
  one "$1" "$2"
fi
