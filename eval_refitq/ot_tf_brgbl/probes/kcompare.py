import sys, os
sys.path.insert(0, '/Users/nmangane/smartpixels/scratch_local/ot_tf_brgbl')
import numpy as np, otcommon as C, geom as G, fittables as FT, fitmodel as FM
from own_resid import stub_arrays, build_rtable
os.environ.setdefault('OTF_TAG', '_p2c')
tab = FT.Table()
mat = FM.Material(build_rtable())
b = np.load(C.OUT + '/ceil_p2c_cap8_ttbar_f08.npz')
sd = dict(np.load(C.OUT + '/seeds_ttbar_f08.npz'))
sel = np.flatnonzero((b['seed'] == 2) & (np.abs(b['eta']) < 0.8) & (b['ev'] < 10))[:6]
evs = {e: stub_arrays(ev['stub']) for e, ev in enumerate(C.read_events('ttbar', 8, 0, 10, tp_table=False))}
for i in sel:
    a = evs[int(b['ev'][i])]; s = int(b['idx'][i]); R = b['R'][i].astype(np.int64)
    p = np.array([sd['s_rinv'][s], sd['s_phi0'][s], sd['s_t'][s], sd['s_z0'][s]]); pt = G.C_B / abs(p[0])
    rows = R[2:]; surfs = np.flatnonzero(rows >= 0) + 1; rows = rows[rows >= 0]
    pj = {k: a[k][rows] for k in ('ps', 'tilt', 'x', 'y', 'z', 'r', 'phi', 'strip', 'flip')}; pj['surf'] = surfs; pj['t'] = p[2]
    sr = np.array([sd['s_inner'][s], sd['s_outer'][s]])
    ss = {k: a[k][sr] for k in ('ps', 'tilt', 'z', 'r', 'phi')}; ss['surf'] = a['surf'][sr]; ss['t'] = p[2]
    K, P, pc = FM.model_KP(p, pt, ss, pj, mat, tab.alpha_sign)
    pattern = int(sum((2 if pj['ps'][k] else 1) * 3 ** int(surfs[k]) for k in range(len(surfs))))
    key = tuple(int(v) for v in FT.key_parts(2, p[2], p[0], p[3], pattern))
    Kt, Pt, fromtab = tab.get(key)
    print('track eta %.2f z0 %.1f pt %.1f surfs %s ps %s tilt %s seed z %s ps %s key %s fromtrain %s n %s' % (np.arcsinh(p[2]), p[3], pt, surfs.tolist(), pj['ps'].astype(int).tolist(), pj['tilt'].astype(int).tolist(), np.round(ss['z'],1).tolist(), ss['ps'].astype(int).tolist(), key, fromtab, tab.sums.get(key, [0,0,0])[2]))
    print('   K tanl row track', np.round(K[2] * 1e3, 2), '\n   K tanl row table', np.round(Kt[2] * 1e3 * (1 if p[2] > 0 else 1), 2))
