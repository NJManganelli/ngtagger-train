import json, sys
O='/Users/nmangane/smartpixels/scratch_local/ot_tf_brgbl/out/'
def fd(d, keys=('rinv_core','phi0_core','tanl_core','z0_core','rinv_w95','tanl_w95','z0_w95')):
    return ' '.join(f"{k.replace('_core','c').replace('_w95','95')} {d[k][0]:+.3f}±{d[k][1]:.3f}" for k in keys if k in d)
for name in sys.argv[1:]:
    for g in ('val','test'):
        try: r=json.load(open(O+f'{name}_eval_{g}.json'))
        except FileNotFoundError: continue
        print('#####', name, g)
        for sec in ('all','seed L1L2','seed L3L4','seed D1D2','seed D3D4','|eta| 0.8-1.6','|eta| 1.6-2.4','pT 2-3'):
            if sec not in r: continue
            v=r[sec]
            print(f"  {sec:14s} n {v['n']:6d} table-chain {fd(v['par_table_minus_par_chain'])}")
            if 'par_table_minus_hyb' in v: print(f"  {'':14s}          table-hyb   {fd(v['par_table_minus_hyb'])}")
            print(f"  {'':14s}          track-chain {fd(v['par_track_minus_par_chain'])}")
