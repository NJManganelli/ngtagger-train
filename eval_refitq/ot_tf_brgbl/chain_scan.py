"""Validation scan of the chain: python -B chain_scan.py <sample> <fnum> <ntrees>"""
import sys

import chain

chain.scan(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]))
