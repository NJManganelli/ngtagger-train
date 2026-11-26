import sys, time
sys.path.insert(0, '/Users/nmangane/smartpixels/scratch_local/ot_tf_brgbl')
import numpy as np, otcommon as C
C.OUT = '/Users/nmangane/smartpixels/scratch_local/ot_tf_brgbl/probes/dfsmoke'
C.num_entries = lambda s, f: 3
import dispfront as F
sys.argv = ['dispfront.py', 'ttbar', '1']
t = time.time(); F.main(); print('time', time.time() - t)
P = np.load(C.OUT + '/dseedsP_ttbar_f01.npz')
B = np.load('/Users/nmangane/smartpixels/scratch_local/ot_tf_brgbl/out/dseeds_ttbar_f01.npz')
mb = B['s_ev'] < 3
print('seeds B3', mb.sum(), 'port', len(P['s_ev']))
kb = set(zip(B['s_ev'][mb], B['s_seed'][mb], B['s_si'][mb], B['s_sm'][mb], B['s_so'][mb]))
kp = set(zip(P['s_ev'], P['s_seed'], P['s_si'], P['s_sm'], P['s_so']))
print('port subset of B3:', len(kp & kb) / max(len(kp), 1), 'B3 kept by port:', len(kp & kb) / max(len(kb), 1))
for sd in (8, 9, 10, 11):
    nb = sum(1 for k in kb if k[1] == sd); npp = sum(1 for k in kp if k[1] == sd)
    print(sd, 'B3', nb, 'port', npp)
hb = B['h_reproduced'][B['h_ev'] < 3]; hp = P['h_reproduced']
print('ext reproduction B3', hb.mean(), len(hb), 'port', hp.mean(), len(hp))
for sd in (8, 9, 10, 11):
    m = P['h_seed'] == sd
    print('  type', sd, 'port', P['h_reproduced'][m].mean() if m.any() else None, m.sum(), 'B3', hb[B['h_seed'][B['h_ev'] < 3] == sd].mean() if m.any() else None)
b = P['tpd_triplets_per_instance']; print('triplets per instance max', b.max(), 'mean', b.mean())
