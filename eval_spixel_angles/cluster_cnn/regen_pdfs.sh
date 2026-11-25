#!/bin/bash
# Regenerate the recent figures as vector PDF (user: PNGs are unreadable).
cd "$(dirname "$0")"; PY=~/smartpixels/ngtagger-train/.pixi/envs/default/bin/python
export OMP_NUM_THREADS=4
for s in image_vs_dump.py resolution_vs_angle_coreRMS.py residuals_by_eta.py angle_confusion_surfaces.py v2_emu_validate.py; do
  echo "[$(date +%H:%M)] $s"; $PY $s > logs_regen_${s%.py}.log 2>&1; echo "  rc=$?"
done
$PY v2_plot.py all main prod barrel_base_gnll barrel_orientside_gnll barrel_pos_hubsig disc_base_gnll disc_orientside_gnll disc_pos_hubsig > logs_regen_v2_plot.log 2>&1
$PY v2_residuals_eta.py prod barrel_base_gnll barrel_orientside_gnll barrel_pos_hubsig > logs_regen_v2_residuals_eta.log 2>&1
