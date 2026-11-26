import sys, os, time
sys.path.insert(0, '/Users/nmangane/smartpixels/scratch_local/ot_tf_brgbl')
import numpy as np
import otcommon as C, geom as G, fitmodel as FM, fittables as FT
from own_resid import stub_arrays, build_rtable
sd = np.load(C.OUT + '/probe_seeds_ttbar_f01_3ev.npz'); cd = np.load(C.OUT + '/cands_ttbar_f01_probe3.npz')
rt = build_rtable(); mat = FM.Material(rt)
evs = C.read_events('ttbar', 1, 0, 3)
own = cd['lab_own'].astype(bool); xi = cd['c_x_idx']
out=[]
for e, ev in enumerate(evs):
    a = stub_arrays(ev['stub']); ci = a['ci']
    for s in np.flatnonzero((sd['s_ev']==e)&(sd['s_tp']>=0)):
        tp=sd['s_tp'][s]; inn,out_=sd['s_inner'][s],sd['s_outer'][s]
        if ci[inn]!=tp or ci[out_]!=tp: continue
        cc = np.flatnonzero(own & (cd['x_seed_idx'][xi]==s))
        if len(cc)<2: continue
        cc = cc[np.lexsort((cd['c_rank'][cc], cd['x_surf'][xi[cc]]))]
        sf = cd['x_surf'][xi[cc]].astype(int); keep=np.r_[True, sf[1:]!=sf[:-1]]; cc=cc[keep]; sf=sf[keep]
        p=np.array([sd['s_rinv'][s],sd['s_phi0'][s],sd['s_t'][s],sd['s_z0'][s]]); pt=G.C_B/abs(p[0])
        Pt,tpt,ok=FT.truth_params(sd,[e],[tp],1.0)
        if not ok[0] or tpt[0]<10: continue
        rows=cd['c_row'][cc]
        pj={k:a[k][rows] for k in ('ps','tilt','x','y','z','r','phi','strip','flip')}; pj['surf']=sf; pj['t']=p[2]
        x,pc=FM.x_of(pj,p,-1.0)
        # predicted from truth: x(p_seed) - x(p_true)
        xt,_=FM.x_of(pj,Pt[0],-1.0)
        sr=np.array([inn,out_]); ss={k:a[k][sr] for k in ('ps','tilt','z','r','phi')}; ss['surf']=a['surf'][sr]; ss['t']=p[2]
        K,P,_,V=FM.model_KP(p,pt,ss,pj,mat,-1.0,want_v=True)
        # also the seed recomputed from the seed stubs
        ps_=FM.exact_seed(a['r'][inn],a['z'][inn],a['phi'][inn],a['r'][out_],a['z'][out_],a['phi'][out_])
        for (k,c,sig),xx,xxt in zip(pc,x,xt):
            out.append((sd['s_seed'][s], sf[k], c, xx, xxt, sig))
        if len(out)>0 and len(out)<20: print('seed', sd['s_seed'][s], 'p',p,'truth',Pt[0],'recomputed',ps_)
out=np.array(out)
for sdt in range(8):
  for S in range(1,12):
    for c in (0,1):
      m=(out[:,0]==sdt)&(out[:,1]==S)&(out[:,2]==c)
      if m.sum()<8: continue
      print(sdt,S,'uv'[c], m.sum(), 'x core um', round(C.core(out[m,3])*1e4), ' x(truth helix) core um', round(C.core(out[m,4])*1e4), 'sigma um', round(np.median(out[m,5])*1e4))
