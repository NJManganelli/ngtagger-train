import sys, time
sys.path.insert(0, '/Users/nmangane/smartpixels/scratch_local/ot_tf_brgbl')
import numpy as np, otcommon as C, chain as CH, fittables as FT, fitmodel as FM
from own_resid import build_rtable
sd = dict(np.load(C.OUT + '/probe_seeds_ttbar_f01_3ev.npz')); cd = dict(np.load(C.OUT + '/cands_ttbar_f01_probe3.npz'))
class FakeTab:
    def __init__(self):
        self.cache={}; self.rt=build_rtable(); self.n_table=0; self.n_model=0
    def get(self, key):
        if key not in self.cache:
            K,P=FT.model_set(key, self.rt, -1.0); self.cache[key]=(K,P,False); self.n_model+=1
        return self.cache[key]
tab=FakeTab()
score = (1.0/(1.0+cd['c_rank'])).astype(np.float32)
t0=time.time()
TOP,SEC=CH.per_surface(sd,cd,score)
F,opt,R,nproj,chi2,ndf,params,ok = CH.run_config(sd,cd,score,TOP,SEC,0.1,100.0,tab)
print('time', time.time()-t0, 'model sets', tab.n_model)
print('ok', ok.sum(), 'of', len(ok), 'opt hist', np.bincount(np.maximum(opt,0)+ (opt<0)*0, minlength=24)[:24])
cn=chi2/np.maximum(ndf,1)
print('chi2/ndf median (ok)', np.median(cn[ok]), 'genuine', np.median(cn[ok&(sd['s_tp']>=0)]), 'fake', np.median(cn[ok&(sd['s_tp']<0)]))
# truth params for genuine: resolution vs seed
P,pt,okp=FT.truth_params(sd, sd['s_ev'], np.maximum(sd['s_tp'],0), 1.0)
g=ok&(sd['s_tp']>=0)&okp
for i,nm in enumerate(['rinv','phi0','t','z0']):
    r=P[g,i]-params[g,i]; r0=P[g,i]-np.column_stack([sd['s_rinv'],sd['s_phi0'],sd['s_t'],sd['s_z0']])[g,i]
    if i==1: r=(r+np.pi)%(2*np.pi)-np.pi; r0=(r0+np.pi)%(2*np.pi)-np.pi
    print(nm, 'seed core', C.core(r0), 'fit core', C.core(r))
