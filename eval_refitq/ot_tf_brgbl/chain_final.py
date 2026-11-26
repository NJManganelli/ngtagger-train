"""python -B chain_final.py <sample> <fnum> <ntrees> <tau> <price> <C> [--inmem]   (chain.final for one forest size)"""
import sys

import chain

chain.final(sys.argv[1], int(sys.argv[2]), (int(sys.argv[3]),), float(sys.argv[4]), float(sys.argv[5]),
            float(sys.argv[6]), "--inmem" in sys.argv)
