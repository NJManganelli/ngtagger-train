import sys
sys.path.insert(0, '/Users/nmangane/smartpixels/scratch_local/ot_tf_brgbl')
import numpy as np, otcommon as C
C.OUT = '/Users/nmangane/smartpixels/scratch_local/ot_tf_brgbl/probes/fsmoke'
import dfilter as F, dchain as DC
sd = DC.load_dseeds('ttbar', 1)
sd = {k: v for k, v in sd.items()}
m = np.flatnonzero(sd['s_ev'] < 2)
for k in list(sd):
    if k.startswith('s_'): sd[k] = sd[k][m]
sd['counts'] = sd['counts'][:2]
DC.load_dseeds = lambda s, f: sd
F.cmd_features('ttbar', 1)
d = np.load(C.OUT + '/dfeat_ttbar_f01.npz')
X = d['X'].astype(np.float32)
print(X.shape, d['y'].sum(), d['disp'].sum(), np.isnan(X).sum())
for name, col in zip(F.FEATS, X.T):
    print(f"{name:12s} {np.nanmedian(col):9.3f} gen {np.nanmedian(col[d['y']]):9.3f} fake {np.nanmedian(col[~d['y']]):9.3f}")
