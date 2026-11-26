import sys
sys.path.insert(0, '/Users/nmangane/smartpixels/scratch_local/ot_tf_brgbl')
import numpy as np, uproot, otcommon as C, geom as G
t = uproot.open(C.nano_path('ttbar', 9))['Events']
a = t.arrays(['L1TTrack_phi', 'L1TTrack_localPhi', 'L1TTrack_phiSector', 'L1TTrack_rInv', 'L1TTrack_tp_phi0', 'L1TTrack_tp_pt',
              'L1TTrack_tp_charge', 'L1TTrack_tpIdx', 'L1TTrack_tp_d0', 'L1TTrack_hwPhi', 'L1TTrack_tp_eta', 'L1TTP_phi0', 'L1TTP_phi', 'L1TTP_pt'], entry_stop=40, library='np')
R = {k: [] for k in ('dphi', 'dphi_tpcol', 'pt', 'q', 'eta', 'sec', 'loc', 'glob', 'rinv', 'd0', 'dphi_prod')}
for i in range(len(a['L1TTrack_phi'])):
    tp = a['L1TTrack_tpIdx'][i].astype(int)
    ok = (tp >= 0) & (a['L1TTrack_tp_pt'][i] > 2) & (np.abs(a['L1TTrack_tp_d0'][i]) < 0.01)
    ph = a['L1TTrack_phi'][i][ok]
    R['dphi'].append(G.wrap(ph - a['L1TTP_phi0'][i][tp[ok]]))
    R['dphi_tpcol'].append(G.wrap(ph - a['L1TTrack_tp_phi0'][i][ok]))
    R['dphi_prod'].append(G.wrap(ph - a['L1TTP_phi'][i][tp[ok]]))
    R['pt'].append(a['L1TTrack_tp_pt'][i][ok]); R['q'].append(a['L1TTrack_tp_charge'][i][ok]); R['eta'].append(a['L1TTrack_tp_eta'][i][ok])
    R['sec'].append(a['L1TTrack_phiSector'][i][ok]); R['loc'].append(a['L1TTrack_localPhi'][i][ok]); R['glob'].append(ph)
    R['rinv'].append(a['L1TTrack_rInv'][i][ok]); R['d0'].append(a['L1TTrack_tp_d0'][i][ok])
R = {k: np.concatenate(v).astype(float) for k, v in R.items()}
print('n', len(R['dphi']), 'core dphi (vs L1TTP_phi0)', C.core(R['dphi']), 'vs tp_phi0 column', C.core(R['dphi_tpcol']), 'vs production phi', C.core(R['dphi_prod']))
for lo, hi in ((2, 3), (3, 5), (5, 10), (10, 30), (30, 1e9)):
    m = (R['pt'] >= lo) & (R['pt'] < hi)
    print(f'pT {lo}-{hi}: n {m.sum()} core {C.core(R["dphi"][m]):.5f} median q+ {np.median(R["dphi"][m & (R["q"] > 0)]):.5f} q- {np.median(R["dphi"][m & (R["q"] < 0)]):.5f}')
# does local phi + sector offset reproduce global?
off = G.wrap(R['glob'] - R['loc'])
print('global - local per sector (first values):', [np.round(np.median(off[R['sec'] == s]), 4) for s in range(9)], 'expected 2pi s/9:', [round(2*np.pi*s/9 - (2*np.pi if s>4 else 0), 4) for s in range(9)])
# residual against phi0 + r*rinv/2 shifts (reference radius test)
for rr in (0, 10, 25, 55):
    print('ref r', rr, 'core', C.core(G.wrap(R['dphi'] + 0.5 * rr * R['rinv'])))
