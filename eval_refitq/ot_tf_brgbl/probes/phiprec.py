import sys
sys.path.insert(0, '/Users/nmangane/smartpixels/scratch_local/ot_tf_brgbl')
import numpy as np, otcommon as C
from own_resid import stub_arrays
ev = C.read_events('ttbar', 8, 0, 3, tp_table=False)
for e in ev:
    a = stub_arrays(e['stub'])
    ph = a['phi'].astype(np.float64); x = a['x'].astype(np.float64); y = a['y'].astype(np.float64); r = a['r'].astype(np.float64)
    phxy = np.arctan2(y, x)
    d = (ph - phxy + np.pi) % (2 * np.pi) - np.pi
    print('n', len(ph), 'dtype', a['phi'].dtype, 'rms(phi - atan2) [rad]', np.std(d), ' * r [um]', np.std(d * r) * 1e4)
    m = np.frexp(ph)[0]
    # mantissa bits used: smallest power of two step present
    bits = [np.max(np.abs(m * 2 ** k - np.round(m * 2 ** k))) for k in (10, 12, 14, 16, 20, 23)]
    print('   phi mantissa residual at 10/12/14/16/20/23 bits', np.round(bits, 4))
    for k in ('x', 'y', 'z', 'r'):
        m = np.frexp(a[k].astype(np.float64))[0]
        print('  ', k, [round(float(np.max(np.abs(m * 2 ** b - np.round(m * 2 ** b)))), 4) for b in (10, 12, 14, 16, 20, 23)])
    break
