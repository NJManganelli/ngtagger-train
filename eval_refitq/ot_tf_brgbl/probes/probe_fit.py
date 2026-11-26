import sys, os, time
sys.path.insert(0, '/Users/nmangane/smartpixels/scratch_local/ot_tf_brgbl')
import numpy as np
import otcommon as C, geom as G, fitmodel as FM, fittables as FT
from own_resid import stub_arrays, build_rtable
sd = np.load(C.OUT + '/probe_seeds_ttbar_f01_3ev.npz'); cd = np.load(C.OUT + '/cands_ttbar_f01_probe3.npz')
rt = build_rtable(); mat = FM.Material(rt)
evs = C.read_events('ttbar', 1, 0, 3)
own = cd['lab_own'].astype(bool); xi = cd['c_x_idx']
seedtype=[]; ptl=[]; res=[]; sres=[]; pulls=[]; chis=[]; t0=time.time(); n=0
for e, ev in enumerate(evs):
    a = stub_arrays(ev['stub']); ci = a['ci']
    for s in np.flatnonzero((sd['s_ev']==e)&(sd['s_tp']>=0)):
        tp=sd['s_tp'][s]; inn,out=sd['s_inner'][s],sd['s_outer'][s]
        if ci[inn]!=tp or ci[out]!=tp: continue
        cc = np.flatnonzero(own & (cd['x_seed_idx'][xi]==s))
        if len(cc)<2: continue
        cc = cc[np.lexsort((cd['c_rank'][cc], cd['x_surf'][xi[cc]]))]
        sf = cd['x_surf'][xi[cc]].astype(int); keep=np.r_[True, sf[1:]!=sf[:-1]]; cc=cc[keep]; sf=sf[keep]
        p=np.array([sd['s_rinv'][s],sd['s_phi0'][s],sd['s_t'][s],sd['s_z0'][s]]); pt=G.C_B/abs(p[0])
        rows=cd['c_row'][cc]
        pj={k:a[k][rows] for k in ('ps','tilt','x','y','z','r','phi','strip','flip')}; pj['surf']=sf; pj['t']=p[2]
        sr=np.array([inn,out]); ss={k:a[k][sr] for k in ('ps','tilt','z','r','phi')}; ss['surf']=a['surf'][sr]; ss['t']=p[2]
        K,P,pc,V = FM.model_KP(p,pt,ss,pj,mat,-1.0,want_v=True)
        x,_=FM.x_of(pj,p,-1.0)
        Pt,tpt,ok=FT.truth_params(sd,[e],[tp],1.0)
        if not ok[0]: continue
        pk=(sd['p_ev'].astype(np.int64)<<32)|sd['p_idx'].astype(np.int64); jd=np.flatnonzero(pk==((e<<32)|int(tp)))
        if not len(jd) or abs(sd['p_d0'][jd[0]])>0.005: continue
        seedtype.append(sd['s_seed'][s]); ptl.append(tpt[0])
        for sgn in (1,):
            r = Pt[0]*np.array([sgn,1,1,1]) - (p + K@x); r[1]=G.wrap(r[1])
            sr_ = Pt[0]*np.array([sgn,1,1,1]) - p; sr_[1]=G.wrap(sr_[1])
        res.append(r); sres.append(sr_); pulls.append(r/np.sqrt(np.diag(V))); chis.append((x@P@x, len(x))); n+=1
print(n, 'tracks', round((time.time()-t0)/max(n,1)*1e3,2), 'ms/track')
res=np.array(res); sres=np.array(sres); pulls=np.array(pulls); chis=np.array(chis)
print('rinv sign check: seed res core', [C.core(sres[:,0]), C.core((-1*sres[:,0]))])
for i,nm in enumerate(['rinv','phi0','t','z0']):
    print(nm, 'seed core', C.core(sres[:,i]), 'fit core', C.core(res[:,i]), 'pull core', round(C.core(pulls[:,i]),3))
print('chi2/ndf median', np.median(chis[:,0]/chis[:,1]))

seedtype=np.array(seedtype); ptl=np.array(ptl)
for sdt in range(8):
  for lo,hi in ((2,4),(4,1e9)):
    m=(seedtype==sdt)&(ptl>=lo)&(ptl<hi)
    if m.sum()<20: continue
    print(sdt, lo, m.sum(), 'seed/fit cores', [ (round(C.core(sres[m,i]),6), round(C.core(res[m,i]),6)) for i in range(4)], 'pulls', [round(C.core(pulls[m,i]),2) for i in range(4)], 'chi2/ndf', round(np.median(chis[m,0]/chis[m,1]),2))
# time the model alone on the last track
import time as _t
t1=_t.time()
for _ in range(200): FM.model_KP(p,pt,ss,pj,mat,-1.0,want_v=True)
print('model alone ms', (_t.time()-t1)/200*1e3)
