"""Re-extract the refit-calibration records (refit_calibration.extract, unchanged code) from the
CNN-angle nanos (cnn_nano_v2, unified cluster schema). Same selection as the itot_tp extract:
perfect tracks, every target cluster vs the UN-UPDATED OT projection. The cluster angles and
their errors in these files are the CNN's (localCotAlpha/Beta, sigAlpha/Beta = static LUT).
Output (large) goes to WDMac; one npz per file so f01/f02 (CNN training events) stay separable."""
import sys, glob, time
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import refit_calibration as RC

NANO = "/Volumes/WDMac/smartpixels_scratch/cnn_nano_v2/itot_cnn_f{:02d}_100ev.root"
GEO = "/Users/nmangane/smartpixels/cmssw/work/otstub_arm/spix_module_geometry_D121.json"
OUT = "/Volumes/WDMac/smartpixels_scratch/refit_cal_cnn/calib_perfect_cnn_f{:02d}.npz"
for i in range(1, 11):
    o = OUT.format(i)
    if Path(o).exists():
        continue
    t0 = time.time()
    D = RC.extract([NANO.format(i)], GEO, log=lambda m: None)
    np.savez_compressed(o, **D)
    print(f"f{i:02d}: {len(D['layer']):,} target clusters, {time.time() - t0:.0f}s", flush=True)
