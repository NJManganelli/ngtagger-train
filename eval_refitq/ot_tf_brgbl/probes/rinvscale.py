import sys
sys.path.insert(0, '/Users/nmangane/smartpixels/scratch_local/ot_tf_brgbl')
import numpy as np, ceil_eval as CE
R, nev = CE.load('val', 'ceil_p2c_cap8')
tru = R['tru'][:, 0]
for k in ('par_chain', 'par_track', 'hyb'):
    par = R[k][:, 0]
    sg = np.sign(np.median(par * tru))
    rel = sg * par / tru - 1
    ae = np.abs(R['eta'])
    print(k)
    for lo, hi in ((0, .4), (.4, .8), (.8, 1.2), (1.2, 1.6), (1.6, 2.0), (2.0, 2.4)):
        m = (ae >= lo) & (ae < hi)
        res = (sg * par - tru)[m]
        q = np.quantile(res, [.16, .5, .84]) * 1e5
        print(f'  |eta| {lo}-{hi} n {m.sum():6d} median rel scale {np.median(rel[m]) * 100:+.3f} %  '
              f'core {(q[2] - q[0]) / 2:.2f}  q+: median res {np.median(res[tru[m] > 0]) * 1e5:+.2f}  q-: {np.median(res[tru[m] < 0]) * 1e5:+.2f}')
