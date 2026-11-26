"""Run a study script in a child process that exits as soon as its parent dies (so the lane guard, which stops the
parent, stops the child too):  python -B childwrap.py <script.py> args..."""
import os
import runpy
import sys
import threading
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
parent = os.getppid()


def watch():
    while True:
        if os.getppid() != parent:
            os._exit(1)
        time.sleep(0.3)


threading.Thread(target=watch, daemon=True).start()
sys.argv = [os.path.join(HERE, sys.argv[1])] + sys.argv[2:]
runpy.run_path(sys.argv[0], run_name="__main__")
