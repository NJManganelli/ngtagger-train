"""Run ONE command under a memory and disk guard.

  python -B run_guarded.py [--limit-gb 1.4] -- <command ...>
- refuses to start if the internal disk has less than 12,288 MB free, or if another guarded job is running (lock file);
- polls the resident memory of the child (and its children) every 0.3 s and kills it when it passes the limit;
- prints the peak resident memory, the wall time and the internal-disk free space before and after, and appends the
  same line to logs/guarded_runs.log.
"""
from __future__ import annotations

import os
import subprocess
import sys
import time

OUT = "/Volumes/WDMac/smartpixels_scratch/direct_regression_bdt"
LOCK = os.path.join(OUT, "logs", "guarded.lock")


def disk_free():
    return int(subprocess.run(["df", "-m", "/"], capture_output=True, text=True).stdout.split("\n")[1].split()[3])


def rss_gb(pid):
    out = subprocess.run(["ps", "-axo", "pid=,ppid=,rss="], capture_output=True, text=True).stdout
    rows = [tuple(int(x) for x in ln.split()) for ln in out.strip().split("\n") if len(ln.split()) == 3]
    kids, tot = {pid}, 0
    for _ in range(4):
        kids |= {p for p, pp, _ in rows if pp in kids}
    for p, _, r in rows:
        if p in kids:
            tot += r
    return tot / 1e6 * 1.024


def main():
    args = sys.argv[1:]
    limit = 1.4
    if args and args[0] == "--limit-gb":
        limit, args = float(args[1]), args[2:]
    if args and args[0] == "--":
        args = args[1:]
    free0 = disk_free()
    if free0 < 12288:
        raise SystemExit(f"internal disk free {free0} MB < 12288 MB: not starting")
    if os.path.exists(LOCK):
        pid = int(open(LOCK).read().strip() or 0)
        if pid and subprocess.run(["ps", "-p", str(pid)], capture_output=True).returncode == 0:
            raise SystemExit(f"another guarded job is running (pid {pid}): not starting")
    open(LOCK, "w").write(str(os.getpid()))
    t0, peak, killed = time.time(), 0.0, False
    try:
        p = subprocess.Popen(args)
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
            f" | peak GB {peak:.3f} | wall s {time.time() - t0:.1f} | disk MB {free0} -> {disk_free()} | {' '.join(args[1:])[:160]}")
    print(line, flush=True)
    open(os.path.join(OUT, "logs", "guarded_runs.log"), "a").write(line + "\n")
    sys.exit(1 if killed else p.returncode)


if __name__ == "__main__":
    main()
