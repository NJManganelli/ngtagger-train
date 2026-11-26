"""(c) diagnosis: the slot rule on position-genuine seeds only (light; reads cands5 crossings and own3 flags)."""
import sys, json, os
sys.path.insert(0, '/Users/nmangane/smartpixels/scratch_local/ot_tf_brgbl')
import numpy as np, otcommon as C
from seeds_report import prompt_mask
names = ['L1','L2','L3','L4','L5','L6','D1','D2','D3','D4','D5']
def load(files):
    out = {k: [] for k in ('surf', 'rank', 'avail', 'posgen', 'prompt')}
    for s, f in files:
        cd = np.load(os.path.join(C.OUT, f"cands5_{s}_f{f:02d}.npz"))
        sd = np.load(os.path.join(C.OUT, f"seeds_{s}_f{f:02d}.npz"))
        o = np.load(os.path.join(C.OUT, f"own3_{s}_f{f:02d}.npz"))
        pg = np.zeros(len(sd['s_ev']), bool); pg[o['o_seed_idx'][o['o_posgen'].astype(bool)]] = True
        si = cd['x_seed_idx']
        pm = prompt_mask(dict(sd), False)
        pk = (sd["p_ev"].astype(np.int64) << 32) | sd["p_idx"].astype(np.int64)
        good = set(pk[pm].tolist())
        sk = (sd["s_ev"].astype(np.int64) << 32) | np.maximum(sd["s_tp"], 0).astype(np.int64)
        sp = np.array([k in good for k in sk.tolist()]) & (sd["s_tp"] >= 0)
        out['surf'].append(cd['x_surf']); out['rank'].append(cd['x_own_rank']); out['avail'].append(cd['x_own_avail'])
        out['posgen'].append(pg[si]); out['prompt'].append(sp[si])
    return {k: np.concatenate(v) for k, v in out.items()}
tr, va = load(C.ROLES['train']), load(C.ROLES['val'])
res = {}
for pop in ('all', 'posgen'):
    sl, loss = {}, {}
    for S in range(1, 12):
        m = (tr['surf'] == S) & tr['avail'] & tr['prompt'] & (tr['posgen'] if pop == 'posgen' else True)
        r = tr['rank'][m]; k = 1
        while k < 16 and np.sum(r >= k) > 0.001 * m.sum():
            k += 1
        mv = (va['surf'] == S) & va['avail'] & va['prompt'] & (va['posgen'] if pop == 'posgen' else True)
        sl[names[S-1]] = k; loss[names[S-1]] = round(float(np.mean(va['rank'][mv] >= k)) * 100, 3)
    res[pop] = {'slots': sl, 'total': sum(sl.values()), 'val_overflow_loss_pct': loss}
    print(pop, sl, sum(sl.values()), loss)
# where do the deep D2 / D4 own ranks come from: posgen or not
for S, nm in ((8, 'D2'), (10, 'D4')):
    m = (va['surf'] == S) & va['avail'] & va['prompt'] & (va['rank'] >= 8)
    print(nm, 'own rank >= 8 on validation:', int(m.sum()), 'of which posgen', int((m & va['posgen']).sum()))
json.dump(res, open(os.path.join(C.OUT, 'slots_p2c_posgen_check.json'), 'w'), indent=1)
