import sys, os
sys.path.insert(0, '/Users/nmangane/smartpixels/scratch_local/ot_tf_brgbl')
import numpy as np, otcommon as C, geom as G, fittables as FT, fitmodel as FM
from own_resid import stub_arrays, build_rtable
tab = FT.Table(); mat = FM.Material(build_rtable())
b = np.load(C.OUT + '/ceil_p2c_cap8_ttbar_f08.npz'); sd = dict(np.load(C.OUT + '/seeds_ttbar_f08.npz'))
sel = np.flatnonzero((b['seed'] == 0) & (np.abs(b['eta']) > 1.3) & (np.abs(b['eta']) < 1.7) & (b['ev'] < 10))[:300]
evs = {e: stub_arrays(ev['stub']) for e, ev in enumerate(C.read_events('ttbar', 8, 0, 10, tp_table=False))}
groups = {}
for i in sel:
    a = evs[int(b['ev'][i])]; s = int(b['idx'][i]); R = b['R'][i].astype(np.int64)
    p = np.array([sd['s_rinv'][s], sd['s_phi0'][s], sd['s_t'][s], sd['s_z0'][s]]); pt = G.C_B / abs(p[0])
    rows = R[2:]; surfs = np.flatnonzero(rows >= 0) + 1; rows = rows[rows >= 0]
    if not len(rows): continue
    pj = {k: a[k][rows] for k in ('ps', 'tilt', 'x', 'y', 'z', 'r', 'phi', 'strip', 'flip')}; pj['surf'] = surfs; pj['t'] = p[2]
    sr = np.array([sd['s_inner'][s], sd['s_outer'][s]])
    ss = {k: a[k][sr] for k in ('ps', 'tilt', 'z', 'r', 'phi')}; ss['surf'] = a['surf'][sr]; ss['t'] = p[2]
    K, P, pc = FM.model_KP(p, pt, ss, pj, mat, tab.alpha_sign)
    pattern = int(sum((2 if pj['ps'][k] else 1) * 3 ** int(surfs[k]) for k in range(len(surfs))))
    key = tuple(int(v) for v in FT.key_parts(0, p[2], p[0], p[3], pattern))
    _, vpos, m = FT.pattern_layout(pattern)
    Km = K.copy()
    if p[2] < 0:
        Km[:, vpos] *= -1; Km[2] *= -1; Km[3] *= -1
    groups.setdefault(key, []).append((np.sign(p[0]), Km))
for key, lst in groups.items():
    if len(lst) < 8: continue
    qs = np.array([q for q, _ in lst]); Ks = np.array([k for _, k in lst])
    kp, km = Ks[qs > 0].mean(0), Ks[qs < 0].mean(0)
    sp = Ks.std(0)
    print('key', key, 'n+', (qs > 0).sum(), 'n-', (qs < 0).sum())
    print('   tanl row  q+', np.round(kp[2] * 1e3, 1), '\n             q-', np.round(km[2] * 1e3, 1), '\n   within-key std', np.round(sp[2] * 1e3, 1))
