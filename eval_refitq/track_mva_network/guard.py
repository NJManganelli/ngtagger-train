"""Run ONE command of the shared-network study under a memory and disk guard.

  python -B guard.py [--limit-gb 1.4] [--time] -- <command ...>

Uses the tree study's measuring functions (direct_regression_bdt/run_guarded.disk_free, rss_gb; imported, not modified),
with this study's own lock file and log under /Volumes/WDMac/smartpixels_scratch/track_mva_shared_network/logs/:
- refuses to start below 12,288 MB free on the internal disk, or while another job of this study runs;
- at most 3 threads (OMP / MKL / BLAS / torch through SHARED_NET_THREADS);
- polls the resident memory of the child and its children every 0.3 s and kills it above the limit;
- --time: runs the command under /usr/bin/time -l (macOS maximum resident set size in the job's own output);
- prints and logs the peak resident memory, the wall time and the internal-disk free space before and after.
"""
from __future__ import annotations

import os
import subprocess
import sys
import time

sys.path.insert(0, "/Users/nmangane/smartpixels/scratch_local/direct_regression_bdt")
from run_guarded import disk_free, rss_gb  # noqa: E402

OUT = "/Volumes/WDMac/smartpixels_scratch/track_mva_shared_network"
LOCK = os.path.join(OUT, "logs", "guard.lock")


def main():
    args = sys.argv[1:]
    limit, timed = 1.4, False
    while args and args[0] in ("--limit-gb", "--time"):
        if args[0] == "--limit-gb":
            limit, args = float(args[1]), args[2:]
        else:
            timed, args = True, args[1:]
    if args and args[0] == "--":
        args = args[1:]
    os.makedirs(os.path.dirname(LOCK), exist_ok=True)
    free0 = disk_free()
    if free0 < 12288:
        raise SystemExit(f"internal disk free {free0} MB < 12288 MB: not starting")
    if os.path.exists(LOCK):
        pid = int(open(LOCK).read().strip() or 0)
        if pid and subprocess.run(["ps", "-p", str(pid)], capture_output=True).returncode == 0:
            raise SystemExit(f"another guarded job of this study is running (pid {pid}): not starting")
    open(LOCK, "w").write(str(os.getpid()))
    t0, peak, killed = time.time(), 0.0, False
    env = dict(os.environ, OMP_NUM_THREADS="3", MKL_NUM_THREADS="3", OPENBLAS_NUM_THREADS="3",
               VECLIB_MAXIMUM_THREADS="3", SHARED_NET_THREADS="3", PYTHONDONTWRITEBYTECODE="1")
    cmd = (["/usr/bin/time", "-l"] if timed else []) + args
    try:
        p = subprocess.Popen(cmd, env=env)
        while p.poll() is None:
            r = rss_gb(p.pid)
            peak = max(peak, r)
            if r > limit:
                p.kill()
                killed = True
                break
            time.sleep(0.3)
        p.wait()
    finally:
        open(LOCK, "w").write("")
    line = (f"{time.strftime('%H:%M:%S')} guarded: {'KILLED over ' + str(limit) + ' GB' if killed else 'exit ' + str(p.returncode)}"
            f" | peak GB {peak:.3f} | wall s {time.time() - t0:.1f} | disk MB {free0} -> {disk_free()} | {' '.join(args[1:])[:240]}")
    print(line, flush=True)
    open(os.path.join(OUT, "logs", "guarded_runs.log"), "a").write(line + "\n")
    sys.exit(1 if killed else p.returncode)


if __name__ == "__main__":
    main()
