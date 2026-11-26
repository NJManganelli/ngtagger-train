import sys
sys.path.insert(0, '/Users/nmangane/smartpixels/scratch_local/ot_tf_brgbl')
import numpy as np, otcommon as C, geom as G, fitmodel as FM, fittables as FT
from own_resid import stub_arrays, build_rtable
sd = dict(np.load(C.OUT + '/probe_seeds_ttbar_f01_3ev.npz')); cd = dict(np.load(C.OUT + '/cands_ttbar_f01_probe3.npz'))
rt = build_rtable(); mat = FM.Material(rt)
evs = C.read_events('ttbar', 1, 0, 3)
own = cd['lab_own'].astype(bool); xi = cd['c_x_idx']
R1=[];R2=[];R0=[]; cache={}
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
        Pt,tpt,ok=FT.truth_params(sd,[e],[tp],1.0)
        pk=(sd['p_ev'].astype(np.int64)<<32)|sd['p_idx'].astype(np.int64); jd=np.flatnonzero(pk==((e<<32)|int(tp)))
        if not ok[0] or not len(jd) or abs(sd['p_d0'][jd[0]])>0.005: continue
        rows=cd['c_row'][cc]
        pj={k:a[k][rows] for k in ('ps','tilt','x','y','z','r','phi','strip','flip')}; pj['surf']=sf; pj['t']=p[2]
        sr=np.array([inn,out]); ss={k:a[k][sr] for k in ('ps','tilt','z','r','phi')}; ss['surf']=a['surf'][sr]; ss['t']=p[2]
        K,P,pc=FM.model_KP(p,pt,ss,pj,mat,-1.0)
        x,_=FM.x_of(pj,p,-1.0)
        pattern=int(sum((2 if pj['ps'][k] else 1)*3**int(sf[k]) for k in range(len(sf))))
        key=tuple(int(v) for v in FT.key_parts(sd['s_seed'][s],p[2],p[0],p[3],pattern))
        if key not in cache: cache[key]=FT.model_set(key, rt, -1.0)
        Km,Pm=cache[key]
        lay,vpos,m=FT.pattern_layout(pattern)
        xm=x.copy()
        if p[2]<0: xm[vpos]*=-1
        dm=Km@xm
        if p[2]<0: dm[2]*=-1; dm[3]*=-1
        r1=Pt[0]-(p+K@x); r2=Pt[0]-(p+dm); r0=Pt[0]-p
        for r in (r1,r2,r0): r[1]=G.wrap(r[1])
        R1.append(r1);R2.append(r2);R0.append(r0)
R1,R2,R0=map(np.array,(R1,R2,R0))
print(len(R1))
for i,nm in enumerate(['rinv','phi0','t','z0']):
    print(nm,'seed',C.core(R0[:,i]),'per-track',C.core(R1[:,i]),'model set',C.core(R2[:,i]))
