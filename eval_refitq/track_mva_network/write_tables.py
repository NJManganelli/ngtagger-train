"""Write the markdown tables of report.py and report2.py to OUT (for the write-up), without the terminal.

  python write_tables.py --scen AAAA -> OUT/tables_<scen>.md, OUT/tables2_<scen>.md (report2 only if its inputs exist)
"""
from __future__ import annotations

import argparse
import contextlib
import io
import sys

import snet


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scen", default="AAAA")
    a = ap.parse_args()
    import report
    import report2
    for mod, name in ((report, "tables"), (report2, "tables2")):
        buf = io.StringIO()
        sys.argv = [mod.__name__, "--scen", a.scen]
        try:
            with contextlib.redirect_stdout(buf):
                mod.main()
        except Exception as e:                      # noqa: BLE001  (report2 needs combined_<scen>.json)
            buf.write(f"\n(not written: {type(e).__name__}: {e})\n")
        (snet.OUT / f"{name}_{a.scen}.md").write_text(buf.getvalue())
        snet.log("written", snet.OUT / f"{name}_{a.scen}.md")


if __name__ == "__main__":
    main()
