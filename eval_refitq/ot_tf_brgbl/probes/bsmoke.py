import sys, time, os
sys.path.insert(0, '/Users/nmangane/smartpixels/scratch_local/ot_tf_brgbl')
os.environ['OTF_DSEEDS'] = 'dseedsP'
import numpy as np, otcommon as C
C.OUT = '/Users/nmangane/smartpixels/scratch_local/ot_tf_brgbl/probes/bsmoke'
C.ROLES['train'] = [('ttbar', 1)]
import dchain as DC, dchain_eval as DE
DE.prompt_tracks = lambda s, f, nt=50: {"ev": np.zeros(0, int), "sector": np.zeros(0, int), "rows": np.zeros((0, 13), int),
                                         "par": np.zeros((0, 4)), "nst": np.zeros(0), "cn": np.zeros(0)}
t = time.time()
DC.cmd_own('ttbar', 1); d = np.load(C.OUT + '/down_ttbar_f01.npz'); print('own records', len(d['u']), time.time() - t)
DC.cmd_windows(); DC.cmd_sample('ttbar', 1); DC.cmd_train(20, tuple(range(1, 12))); print('trained', time.time() - t)
DC.TAUS_D = (0.6,); DC.CGRID_D = (10.0,)
DC.cmd_run('ttbar', 8, nts=(20,)); print('run', time.time() - t)
import json
r = json.load(open(C.OUT + '/drun_ttbar_f08.json'))
print('hybrid ext', {k: r['hybrid_ext'][k] for k in ('eff_displaced', 'fakes_per_event', 'tracks_per_event', 'n_displaced_particles')})
print('config', {k: r['configs'][0][k] for k in ('eff_displaced', 'fakes_per_event', 'dups_per_event', 'displaced_tracks_per_event')}, r['configs'][0].get('eff_vs_rprod'))
