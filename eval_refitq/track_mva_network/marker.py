"""Write a done marker: python marker.py NAME -> OUT/logs/DONE_<NAME> (time stamp inside)."""
import sys
import time

import snet

(snet.LOGS / f"DONE_{sys.argv[1]}").write_text(time.strftime("%Y-%m-%d %H:%M:%S") + "\n")
