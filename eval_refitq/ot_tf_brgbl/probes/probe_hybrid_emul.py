import sys, time, dataclasses
sys.path.insert(0, '/Users/nmangane/smartpixels/scratch_local/ot_tf_brgbl')
import numpy as np, otcommon as C, ot_chain as OC
OC.set_discs(True, True)
evs = C.read_events('ttbar', 9, 0, 1, tp_table=False)
for caps in (True, False):
    t0 = time.time()
    cp = OC.event_copies(evs[0]['stub'], evs[0]['dtc'])
    nodr, dr = OC.run_copies(cp, caps=caps)
    print('caps', caps, 'tracks', len(dr), 'nodr', len(nodr), 'time', round(time.time() - t0, 1), 'nano L1TTrack', len(evs[0]['trk']['pt']))
