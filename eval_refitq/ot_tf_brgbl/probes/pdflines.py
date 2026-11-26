"""Text-like lines from pdftext output: python3 -I pdflines.py <pdf> <out.txt>"""
import subprocess, sys
raw = subprocess.run([sys.executable, '-I', '/Users/nmangane/smartpixels/scratch_local/ot_tf_brgbl/probes/pdftext.py', sys.argv[1]], capture_output=True).stdout
keep = []
for l in raw.split(b'\n'):
    if 12 < len(l) < 500:
        a = sum(1 for c in l if 48 <= c <= 122)
        if a > 0.75 * len(l):
            keep.append(l.decode('latin-1'))
open(sys.argv[2], 'w').write('\n'.join(keep))
print(len(keep))
