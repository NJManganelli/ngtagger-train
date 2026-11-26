import sys, time
sys.path.insert(0, '/Users/nmangane/smartpixels/scratch_local/ot_tf_brgbl')
import otcommon as C
C.OUT = '/Users/nmangane/smartpixels/scratch_local/ot_tf_brgbl/probes/h4smoke'
C.num_entries = lambda s, f: 3
import hyb4
for npar in (5, 4):
    sys.argv = ['hyb4.py', 'ttbar', '9', str(npar)]
    t = time.time(); hyb4.main(); print('npar', npar, time.time() - t)
import numpy as np
a = np.load(C.OUT + '/hyb5_ttbar_f09.npz'); b = np.load(C.OUT + '/hyb4_ttbar_f09.npz')
print('tracks', len(a['ev']), len(b['ev']), 'd0 4par max', np.abs(b['d0']).max(), 'fakes', (a['tp'] < 0).sum(), (b['tp'] < 0).sum())
