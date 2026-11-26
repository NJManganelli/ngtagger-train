import sys
sys.path.insert(0, '/Users/nmangane/smartpixels/scratch_local/ot_tf_brgbl')
import numpy as np, ceil_eval as CE, otcommon as C, geom as G
R, nev = CE.load('val', 'ceil_p2c_cap8')
tru = R['tru']; ae = np.abs(R['eta'])
for k in ('par_chain', 'par_track', 'hyb'):
    d = G.wrap(R[k][:, 1] - tru[:, 1])
    print(k, ' '.join(f'{lo}-{hi}: {np.median(d[(ae>=lo)&(ae<hi)&(tru[:,0]>0)])*1e3:+.3f}/{np.median(d[(ae>=lo)&(ae<hi)&(tru[:,0]<0)])*1e3:+.3f}'
                      for lo, hi in ((0, .8), (1.2, 1.6), (1.6, 2.0), (2.0, 2.4))))
cal = np.load(C.OUT + '/fit_calib_p3_m2f.npz')
eta = np.abs(cal['eta']); t0 = cal['tru0']; d1 = G.wrap(cal['est1'] - cal['tru1']); pt = cal['pt']
sg = np.sign(np.median(cal['est0'] * t0))
print('training per-track fits: phi0 median by sign of truth 1/R (chain convention), pT 2-4 GeV')
for lo, hi in ((0, .8), (1.2, 1.6), (1.6, 2.0), (2.0, 2.4)):
    m = (eta >= lo) & (eta < hi) & (pt < 4)
    print(f'  {lo}-{hi}: +: {np.median(d1[m & (t0 > 0)]) * 1e3:+.3f}  -: {np.median(d1[m & (t0 < 0)]) * 1e3:+.3f}  n {m.sum()}')
print('validation particles pT 2-4 (truth charge sign)')
d = G.wrap(R['par_chain'][:, 1] - tru[:, 1])
for lo, hi in ((0, .8), (1.2, 1.6), (1.6, 2.0), (2.0, 2.4)):
    m = (ae >= lo) & (ae < hi) & (R['pt'] < 4)
    print(f'  {lo}-{hi}: q+: {np.median(d[m & (tru[:, 0] > 0)]) * 1e3:+.3f}  q-: {np.median(d[m & (tru[:, 0] < 0)]) * 1e3:+.3f}')
