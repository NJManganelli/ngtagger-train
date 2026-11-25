"""Export the v4 (CNN) refit calibrations with refit_calibration_fit.export_refit_calibration (format
'v3' file layout, unchanged loader): hybrid seed fit_v4cnn_seed.json, tkLayout material x1, R tables
R_tables_cnn_<opt>.json (positions == v3; angle scales per option). One file per angle option for
the study-20 AAAA comparison; the CHOSEN option is also written as refit_calibration_v4_cnn.json
(argument)."""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import refit_calibration_fit as F

rel = lambda p: str(p.relative_to(HERE.parents[1]))
for opt in ("lut", "nobeta", "noang"):
    out = HERE / f"refit_calibration_v4_cnn_{opt}.json"
    F.export_refit_calibration(rel(HERE / "fit_v4cnn_seed.json"), rel(HERE / f"R_tables_cnn_{opt}.json"), out, 1.0)
    print("wrote", out)
if len(sys.argv) > 1:
    opt = sys.argv[1]
    out = HERE / "refit_calibration_v4_cnn.json"
    F.export_refit_calibration(rel(HERE / "fit_v4cnn_seed.json"), rel(HERE / f"R_tables_cnn_{opt}.json"), out, 1.0)
    print(f"wrote {out} (angle option {opt})")
