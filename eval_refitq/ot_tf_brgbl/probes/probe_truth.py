import sys
sys.path.insert(0, '/Users/nmangane/smartpixels/scratch_local/ot_tf_brgbl')
import numpy as np, otcommon as C, geom as G
evs = C.read_events('ttbar', 1, 0, 2)
for ev in evs:
    st=ev['stub']; tp=ev['tp']
    ci=np.asarray(st['tpIdxInner']); r=np.asarray(st['r']); phi=np.asarray(st['phi']); z=np.asarray(st['z']); lay=np.asarray(st['layer'])
    pt=np.asarray(tp['pt']); sel=np.flatnonzero((pt>10)&(np.asarray(tp['bx'])==0)&(np.abs(np.asarray(tp['d0']))<0.05))
    U={}
    for T in sel:
        rows=np.flatnonzero(ci==T)
        if not len(rows): continue
        q=tp['charge'][T]; rinv=q*G.C_B/pt[T]; ph0=tp['phi0'][T]; t=np.sinh(tp['eta'][T]); z0=tp['z0'][T]
        for sgn in (1,-1):
            u=r[rows]*G.wrap(phi[rows]-G.phi_at_r(r[rows],ph0,sgn*rinv))
            U.setdefault(sgn,[]).append(u)
        # with phi at production
        pass
        U.setdefault('lay',[]).append(lay[rows])
    lays=np.concatenate(U['lay'])
    for k in (1,-1):
        u=np.concatenate(U[k]); print(k, 'all core um', round(C.core(u)*1e4,1), {L: round(C.core(u[lays==L])*1e4,1) for L in (1,2,3,4,5,6)})
