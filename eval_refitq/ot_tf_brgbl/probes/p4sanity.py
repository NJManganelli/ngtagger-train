import sys
sys.path.insert(0, '/Users/nmangane/smartpixels/scratch_local/ot_tf_brgbl')
import numpy as np, otcommon as C, fitmodel as FM, fittables as FT
from own_resid import stub_arrays
R = C.OUT + '/rec_OTBRGBL/'
r = dict(np.load(R + 'prompt_ttbar_f08.npz')); t = dict(np.load(R + 'prompt_truth_ttbar_f08.npz'))
pr = r['present']
print('prompt: present stubs', pr.sum(), 'u_fit finite where present', np.isfinite(r['u_fit'][pr]).mean(),
      'v_fit finite where PS', np.isfinite(r['v_fit'][pr & r['ps']]).mean(), 'v_fit NaN where 2S', np.isnan(r['v_fit'][pr & ~r['ps']]).mean())
print('  score in (0,1] where present', ((r['score'][pr] > 0) & (r['score'][pr] <= 1)).mean(), 'score >= tau 0.6', (r['score'][pr] >= 0.6).mean())
print('  second-choice stubs', r['second_choice'].sum(), 'skipped surfaces', r['skipped'].sum(), 'option>0', (r['option'] > 0).sum())
print('  |u_fit| median um clean vs fake', np.nanmedian(np.abs(r['u_fit'][pr & t['label_clean'][:, None]])) * 1e4, np.nanmedian(np.abs(r['u_fit'][pr & ~t['label_loose'][:, None]])) * 1e4)
print('  |u_seed| median um', np.nanmedian(np.abs(r['u_seed'][pr])) * 1e4, ' corr(chi2, meas sums)', np.corrcoef(r['chi2'], r['chi2_rphi_meas'] + r['chi2_rz_meas'])[0, 1])
tab = FT.Table(C.OUT + '/fittab_p2c_qxf2.pkl')
ev = C.read_events('ttbar', 8, 0, 3, tp_table=False)
bad = 0; nchk = 0
for e in range(3):
    a = stub_arrays(ev[e]['stub'])
    for i in np.flatnonzero(r['ev_index'] == e)[:80]:
        q = np.array([r['seed_rinv'][i], r['seed_phi0'][i], r['seed_tanl'][i], r['seed_z0'][i]])
        surfs = np.flatnonzero(pr[i]) + 1; rr = r['stub_index'][i][pr[i]]
        if not len(rr): continue
        pj = {k: a[k][rr] for k in ('ps', 'tilt', 'x', 'y', 'z', 'r', 'phi', 'strip', 'flip')}; pj['surf'] = surfs; pj['t'] = q[2]
        x, pc = FM.x_of(pj, q, tab.alpha_sign)
        for (k, c, _), xv in zip(pc, x):
            ref = r['u_seed'][i, surfs[k] - 1] if c == 0 else r['v_seed'][i, surfs[k] - 1]
            nchk += 1; bad += abs(xv - ref) > 1e-4
print('  u/v seed recomputed at the seed helix vs recorded: checked', nchk, 'off by > 1 um:', bad)
d = dict(np.load(R + 'displaced_ttbar_f08.npz')); dt = dict(np.load(R + 'displaced_truth_ttbar_f08.npz'))
dp = d['present']
print('displaced: present', dp.sum(), 'u_fit finite', np.isfinite(d['u_fit'][dp]).mean(), 'loose', dt['label_loose'].mean(), 'clean', dt['label_clean'].mean(),
      'params differ by field', np.mean(d['rinv'] != d['rinv_nofield']), 'tanl equal', np.array_equal(d['tanl'], d['tanl_nofield']))
