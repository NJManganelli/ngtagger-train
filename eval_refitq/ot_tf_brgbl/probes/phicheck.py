import sys, pickle
sys.path.insert(0, '/Users/nmangane/smartpixels/scratch_local/ot_tf_brgbl')
import numpy as np, ceil_eval as CE, otcommon as C
fc = pickle.load(open(C.OUT + '/fittab_p2c_m2f.pkl', 'rb'))['fcorr']
print('a [cm] L1L2:', np.round(fc[0, :, 1], 3)); print('a D3D4:', np.round(fc[5, :, 1], 3)); print('b% L1L2', np.round(fc[0, :, 0] * 100, 2))
for v in (None, 'scr_p2c_m2', 'scr_p2c_m2f'):
    R, nev = CE.load('val', 'ceil_p2c_cap8', v)
    par = R['par_table']; tru = R['tru']
    dphi = (par[:, 1] - tru[:, 1] + np.pi) % (2 * np.pi) - np.pi
    ae = np.abs(R['eta'])
    print(v or 'baseline table')
    for lo, hi in ((0, .8), (.8, 1.2), (1.2, 1.6), (1.6, 2.0), (2.0, 2.4)):
        m = (ae >= lo) & (ae < hi)
        qp, qm = m & (tru[:, 0] > 0), m & (tru[:, 0] < 0)
        core = lambda x: np.diff(np.quantile(x, [.16, .84]))[0] / 2 * 1e3
        print(f'  |eta| {lo}-{hi}: phi0 median q+ {np.median(dphi[qp]) * 1e3:+.3f} q- {np.median(dphi[qm]) * 1e3:+.3f}  core {core(dphi[m]):.3f}'
              f'  core q+ {core(dphi[qp]):.3f} q- {core(dphi[qm]):.3f}')
