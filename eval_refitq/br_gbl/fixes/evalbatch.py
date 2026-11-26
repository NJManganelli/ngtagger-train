"""Several fixeval.py comparisons in one lane job (each argument is one comparison's options, quoted).

  python -B evalbatch.py "--set val --lines a,b --name x" "--set test --lines a,b --name y"
"""
import argparse
import shlex
import sys

import fixeval

if __name__ == "__main__":
    for spec in sys.argv[1:]:
        ap = argparse.ArgumentParser()
        ap.add_argument("--set", default="val")
        ap.add_argument("--lines", default="")
        ap.add_argument("--pairs", default="")
        ap.add_argument("--name", default="")
        ap.add_argument("--nboot", type=int, default=200)
        fixeval.compare(ap.parse_args(shlex.split(spec)))
