import sys
sys.path.insert(0, '/Users/nmangane/smartpixels/scratch_local/ot_tf_brgbl/probes/kfold')   # the pre-change port first
sys.path.insert(1, '/Users/nmangane/smartpixels/scratch_local/ot_tf_brgbl')
import cmssw_kf as KF
assert not hasattr(KF, 'set_npar')
KF.set_npar = lambda n: None
import otcommon as C
C.OUT = '/Users/nmangane/smartpixels/scratch_local/ot_tf_brgbl/probes/h4old'
C.num_entries = lambda s, f: 3
import hyb4
assert hyb4.KF is KF
sys.argv = ['hyb4.py', 'ttbar', '9', '5']
hyb4.main()
import numpy as np
a = np.load('/Users/nmangane/smartpixels/scratch_local/ot_tf_brgbl/probes/h4smoke/hyb5_ttbar_f09.npz')
b = np.load(C.OUT + '/hyb5_ttbar_f09.npz')
print('identical to the pre-change port:', all(np.array_equal(a[k], b[k]) for k in a.files))
