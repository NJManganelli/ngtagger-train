import sys, os, subprocess, time
sys.path.insert(0, '/Users/nmangane/smartpixels/scratch_local/ot_tf_brgbl')
def rss():
    return int(subprocess.run(['ps','-o','rss=','-p',str(os.getpid())],capture_output=True,text=True).stdout)/1e6
import numpy as np, otcommon as C, chain as CH, fittables as FT
print('import', rss(), flush=True)
sd, cd, scores = CH.load_inputs('ttbar', 8, 50, False); print('inputs', rss(), flush=True)
tab = FT.Table(); print('table', rss(), flush=True)
T = CH.Truth('ttbar', 8, sd); print('truth', rss(), flush=True)
score = scores[50]
TOP, SEC = CH.per_surface(sd, cd, score); print('per_surface', rss(), flush=True)
F = CH.fit_options(sd, cd, score, TOP, SEC, 0.5, tab); print('fit_options', rss(), 'sets', tab.n_table, tab.n_model, flush=True)
F, opt, R, nproj, chi2, ndf, params, ok = CH.run_config(sd, cd, score, TOP, SEC, 0.5, 25.0, tab, F); print('config', rss(), flush=True)
