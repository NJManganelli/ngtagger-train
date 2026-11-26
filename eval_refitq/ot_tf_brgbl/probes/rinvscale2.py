import sys
sys.path.insert(0, '/Users/nmangane/smartpixels/scratch_local/ot_tf_brgbl')
import numpy as np, ceil_eval as CE
R, nev = CE.load('val', 'ceil_p2c_cap8')
tru = R['tru']; par = R['par_chain']
sg = np.sign(np.median(par[:, 0] * tru[:, 0]))
rel = sg * par[:, 0] / tru[:, 0] - 1
ae = np.abs(R['eta']); pt = R['pt']; zs = tru[:, 3] * np.sign(R['eta'])
dphi = par[:, 1] - tru[:, 1]; dphi = (dphi + np.pi) % (2 * np.pi) - np.pi
print('median rel 1/R scale [%] by |eta| (cols) and pT class (rows)')
eb = [(0, .8), (.8, 1.2), (1.2, 1.6), (1.6, 2.0), (2.0, 2.4)]
for lo, hi in ((2, 3), (3, 5), (5, 10), (10, 1e9)):
    print(f' pT {lo}-{hi}', ' '.join(f'{np.median(rel[(ae >= a) & (ae < b) & (pt >= lo) & (pt < hi)]) * 100:+.2f}' for a, b in eb))
print('by z0 * sign(eta): < -5, -5..0, 0..5, > 5')
for zl, zh in ((-99, -5), (-5, 0), (0, 5), (5, 99)):
    print(f' z {zl}..{zh}', ' '.join(f'{np.median(rel[(ae >= a) & (ae < b) & (zs >= zl) & (zs < zh)]) * 100:+.2f}' for a, b in eb))
print('by seed type (L1L2 0, L2L3 1, L3L4 2, L5L6 3, D1D2 4, D3D4 5, L1D1 6, L2D1 7)')
for s in range(8):
    print(f' seed {s}', ' '.join((f'{np.median(rel[m]) * 100:+.2f}' if (m := (ae >= a) & (ae < b) & (R["seed"] == s)).sum() > 50 else '  .  ') for a, b in eb))
print('phi0 residual median [mrad] per charge sign, by |eta|')
for q in (1, -1):
    print(f' q {q:+d}', ' '.join(f'{np.median(dphi[(ae >= a) & (ae < b) & (np.sign(tru[:, 0]) == q)]) * 1e3:+.3f}' for a, b in eb))
