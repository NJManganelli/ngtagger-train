"""Phase 4: the closure check in its own lane job (p4closure.py, with the end state's final-record tag)."""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
e = dict(os.environ, OTF_FINALTAG="_cap8_qxf2", OTF_EMU_REFS="hyb4,hyb4m")
r = subprocess.run([sys.executable, "-B", os.path.join(HERE, "childwrap.py"), "p4closure.py"], env=e)
sys.exit(r.returncode)
