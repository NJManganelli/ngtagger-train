"""Score the candidates of one file with the trained forests: python -B score_rk.py <sample> <fnum> <ntrees>"""
import sys

import rankers

rankers.score(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]))
