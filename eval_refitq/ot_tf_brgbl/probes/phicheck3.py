import sys, pickle
sys.path.insert(0, '/Users/nmangane/smartpixels/scratch_local/ot_tf_brgbl')
import numpy as np, ceil_eval as CE, otcommon as C, geom as G
R, nev = CE.load('val', 'ceil_p2c_cap8', 'scr_p2c_m2f')
tru = R['tru']; ae = np.abs(R['eta'])
sg = np.sign(np.median(R['par_table'][:, 0] * tru[:, 0]))
d0 = sg * R['par_table'][:, 0] - tru[:, 0]
print('after M3, 1/R residual median per charge (1e-5/cm):', ' '.join(f'{lo}-{hi}: {np.median(d0[(ae>=lo)&(ae<hi)&(tru[:,0]>0)])*1e5:+.2f}/{np.median(d0[(ae>=lo)&(ae<hi)&(tru[:,0]<0)])*1e5:+.2f}' for lo, hi in ((0, .8), (1.2, 1.6), (1.6, 2.0), (2.0, 2.4))))
cal = np.load(C.OUT + '/fit_calib_p3_m2f.npz')
eta = np.abs(cal['eta']); t0 = cal['tru0']; d1 = G.wrap(cal['est1'] - cal['tru1']); seed = cal['seed']
fc = pickle.load(open(C.OUT + '/fittab_p2c_m2f.pkl', 'rb'))['fcorr']
print('L1L2 a: least squares vs median of ratio vs median-per-charge')
for e in (2, 12, 14, 16, 18, 20, 22):
    m = (seed == 0) & ((eta / 0.1).astype(int) == e)
    if m.sum() < 100: continue
    r = d1[m] / t0[m]
    hp, hm = np.median(d1[m & (t0 > 0)]), np.median(d1[m & (t0 < 0)])
    mt = np.mean(np.abs(t0[m]))
    print(f'  bin {e}: LS {fc[0, e, 1]:+.3f}  median ratio {np.median(r):+.3f}  per-charge {(hp - hm) / (2 * mt):+.3f}  n {m.sum()}')
