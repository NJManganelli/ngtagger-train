import sys, os, time
sys.path.insert(0, '/Users/nmangane/smartpixels/scratch_local/ot_tf_brgbl')
import numpy as np, otcommon as C
C.OUT = '/Users/nmangane/smartpixels/scratch_local/ot_tf_brgbl/probes/dsmoke'
import dchain as DC, dchain_eval as DE
DE.prompt_tracks = lambda s, f, nt=50: {"ev": np.zeros(0, int), "sector": np.zeros(0, int), "rows": np.zeros((0, 13), int),
                                         "par": np.zeros((0, 4)), "nst": np.zeros(0), "cn": np.zeros(0)}
orig = DC.load_dseeds
t = time.time()
DC.cmd_run('ttbar', 1, only=(20, 0.5, 25.0, 20.0)); print('run', time.time() - t)
import json
r = json.load(open(C.OUT + '/drun_n20_ttbar_f01.json'))
print('hybrid', r['hybrid_ext']); print('config', r['configs'][0])
