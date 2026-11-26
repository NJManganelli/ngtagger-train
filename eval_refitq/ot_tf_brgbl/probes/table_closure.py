"""Closure of the ported VM tables against the CMSSW dump (VMTableInner*, VMTableOuter* = the non-combined tables)."""
import sys, re
sys.path.insert(0, '/Users/nmangane/smartpixels/scratch_local/ot_tf_brgbl')
import numpy as np
import dispfront as F
LUT = '/Users/nmangane/smartpixels/scratch_local/ot_tf_brgbl/hybrid/luts/'
def read_tab(name):
    s = open(LUT + name).read()
    return np.array([int(x) for x in re.findall(r'-?\d+', s)], np.int64)
names = {'L1': 0, 'L2': 1, 'L3': 2, 'L4': 3, 'L5': 4, 'L6': 5, 'D1': 6, 'D2': 7, 'D3': 8, 'D4': 9, 'D5': 10}
for nm, kind in (('VMTableInnerL1L2.tab', 'inner'), ('VMTableInnerL2L3.tab', 'inner'), ('VMTableInnerL3L4.tab', 'inner'),
                 ('VMTableInnerL5L6.tab', 'inner'), ('VMTableInnerD1D2.tab', 'inner'), ('VMTableInnerD3D4.tab', 'inner'),
                 ('VMTableOuterL2.tab', 'me'), ('VMTableOuterL3.tab', 'me'), ('VMTableOuterL4.tab', 'me'),
                 ('VMTableOuterL6.tab', 'me'), ('VMTableOuterD1.tab', 'disk'), ('VMTableOuterD2.tab', 'disk'), ('VMTableOuterD4.tab', 'disk')):
    ld = names[re.findall(r'(L\d|D\d)', nm.replace('VMTableInner', '').replace('VMTableOuter', ''))[0]]
    ref = read_tab(nm)
    mine = F.table(ld, kind)
    n = min(len(ref), len(mine))
    print(f"{nm:24s} {kind:6s} sizes {len(ref)} {len(mine)}  identical {np.mean(ref[:n] == mine[:n]):.4f}  ndiff {int(np.sum(ref[:n] != mine[:n]))}")
for nm, ld in (('VMTableInnerL1D1.tab', 0), ('VMTableInnerL2D1.tab', 1)):
    ref = read_tab(nm); mine = F.table(ld, 'inneroverlap')
    print(f"{nm:24s} overlap sizes {len(ref)} {len(mine)} identical {np.mean(ref == mine):.4f}")
