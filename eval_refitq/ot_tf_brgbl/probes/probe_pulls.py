import sys
sys.path.insert(0, '/Users/nmangane/smartpixels/scratch_local/ot_tf_brgbl')
import numpy as np, otcommon as C, geom as G, fitmodel as FM
from own_resid import stub_arrays, build_rtable
rt = build_rtable(); mat = FM.Material(rt)
evs = C.read_events('ttbar', 1, 0, 6)
rec=[]
for ev in evs:
    a=stub_arrays(ev['stub']); tp=ev['tp']; ci=a['ci']
    pt=np.asarray(tp['pt']); sel=np.flatnonzero((pt>2)&(np.asarray(tp['bx'])==0)&(np.abs(np.asarray(tp['d0']))<0.003)&(np.abs(np.asarray(tp['eta']))<2.4))
    for T in sel:
        rows=np.flatnonzero(ci==T)
        if len(rows)<3: continue
        q=tp['charge'][T]; p=np.array([q*G.C_B/pt[T], tp['phi0'][T], np.sinh(tp['eta'][T]), tp['z0'][T]])
        pj={k:a[k][rows] for k in ('ps','tilt','x','y','z','r','phi','strip','flip')}; pj['surf']=a['surf'][rows]; pj['t']=p[2]
        x,pc=FM.x_of(pj,p,-1.0)
        S,th2,sec=mat.scatterers(p,pt[T])
        s_k=G.s_at_r(pj['r'],p[0])
        for i,(k,c,sig) in enumerate(pc):
            lever=np.maximum(s_k[k]-S,0)*(S<s_k[k]-1e-6)
            var_s=np.sum(lever**2*th2)*(sec**2 if c==0 else sec**4)
            rec.append((pj['surf'][k], c, pj['ps'][k], pt[T], x[i], sig, np.sqrt(var_s)))
rec=np.array(rec, float)
for S in range(1,12):
  for c in (0,1):
    for lo,hi in ((2,3),(3,6),(6,15),(15,1e9)):
      m=(rec[:,0]==S)&(rec[:,1]==c)&(rec[:,3]>=lo)&(rec[:,3]<hi)
      if m.sum()<30: continue
      tot=np.sqrt(rec[m,5]**2+rec[m,6]**2)
      print(G.NAME[S],'uv'[c],f'pT {lo}-{hi}',int(m.sum()),'resid core um',round(C.core(rec[m,4])*1e4,1),'model sig um: noise',round(np.median(rec[m,5])*1e4,1),'scat',round(np.median(rec[m,6])*1e4,1),'pull core',round(C.core(rec[m,4]/tot),2))
