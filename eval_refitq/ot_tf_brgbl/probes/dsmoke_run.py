import sys, os, time
sys.path.insert(0, '/Users/nmangane/smartpixels/scratch_local/ot_tf_brgbl')
import numpy as np, otcommon as C
C.OUT = '/Users/nmangane/smartpixels/scratch_local/ot_tf_brgbl/probes/dsmoke'
C.ROLES['train'] = [('ttbar', 1)]
import dchain as DC
t = time.time()
DC.cmd_own('ttbar', 1); print('own', time.time() - t)
d = np.load(C.OUT + '/down_ttbar_f01.npz'); print('own records', len(d['u']))
DC.cmd_windows(); print('windows', time.time() - t)
DC.cmd_sample('ttbar', 1); print('sample', time.time() - t)
DC.cmd_train(20, tuple(range(1, 12))); print('train', time.time() - t)
DC.CGRID_D = (20.0,); DC.TAUS_D = (0.5,); DC.PRICES_D = (25.0,)
print(open(C.OUT + '/slots_d.json').read()[:300])
