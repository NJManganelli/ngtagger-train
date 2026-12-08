"""The heavy-job lane: one machine-wide lock plus the checks a launcher makes before a
heavy job (census, tagger training, replay scan, CMSSW cmsRun or build in Docker).

Rules implemented here (plan App. C.3-3):
  * one lock for the whole machine: an flock on <lane>/heavy.lock. The kernel drops it
    when every process holding the descriptor has exited, so a crashed holder never
    leaves a stale lock; holder.json records who took it (pid, job, command) and is
    reported as stale when its pid is gone;
  * legacy launchers that cannot take the lock are waited on by their command lines,
    always with the bracketed pgrep form (``pgrep -lf "[t]p_findability[.]py"``), which
    cannot match the waiting process's own command line; the launcher also skips its own
    pid and its ancestors;
  * Docker is checked INSIDE the container (``docker exec <c> ps -C cmsRun,scram``):
    host command lines miss ``docker exec -d``;
  * resources (free memory, disk, swap) are checked before every launch;
  * every wait, skip, acquisition, re-check and release is one JSON line in <lane>/heavy.log.

Slots (the CMSSW lane). <lane>/slots holds N, read at every attempt; absent, unreadable
or 1, the lane is the single lock above, unchanged. With N >= 2:
  * a cmsRun job (lane_mode "shared") holds an exclusive flock on the first free
    <lane>/heavy.<i>.lock (i = 1..N) and a SHARED flock on heavy.lock. Every other job
    ("exclusive": a scram build or test, any other command or kind) holds heavy.lock
    exclusively, as before. The shared flock keeps out every exclusive holder -- a build,
    a job launched at N = 1, a launcher from before the slots -- and they keep it out;
  * a cmsRun job enters only when the occupied slots -- per container the larger of its
    held slots and its cmsRun processes, plus legacy processes -- are fewer than N, no
    scram runs in any container, the Docker VM has
    at least M GB available (<lane>/vm_mem_min_gb, default 6.5), no other slot was taken
    within <lane>/stagger_s seconds (default 120, so the previous job's cmsRun is running
    and its memory shows), and no exclusive job is waiting. The decision is made with
    the locks held, under <lane>/heavy.entry.lock;
  * an exclusive job waiting at N >= 2 holds <lane>/heavy.pending.lock, so overlapping
    cmsRun jobs cannot starve it; it enters when no cmsRun or scram runs in any container;
  * holder.<i>.json records who holds slot i (holder.json the exclusive holder); the
    heavy.log events of a job carry its slot ("all" for an exclusive job).

Stdlib only.
"""
from __future__ import annotations

import fcntl
import glob
import json
import os
import re
import shutil
import socket
import subprocess
import sys
import time

HOME = os.path.expanduser("~")
LANE_DIR = os.environ.get("SP_HEAVY_DIR", os.path.join(HOME, "smartpixels", "heavy_lane"))
DOCKER_CONTAINER = os.environ.get("SP_DOCKER_CONTAINER", "cmssw-el9-native-1")
DOCKER_PROCS = ("cmsRun", "scram")

# Launchers that do not take the lock (plan C.3-3), plus the CMSSW production driver,
# which leaves Docker idle for seconds between files and checks only for cmsRun itself.
LEGACY_PATTERNS = (
    "tp_findability.py",
    "tagger_sp/train.py",
    "run_d0.sh",
    "export_site.py",
    "spix_combinatorics_omnibus.py",
    "ot_refit_projection.py",
    "train-trackmva",
    "drive_v2.sh",
)

# RESOURCE RULE defaults: free memory >= 25 %, >= 10 GB free on the internal disk.
MEM_MIN_FREE_PCT = 25
DISK_MIN_GB = 10.0

# Slots: the files in the lane directory and their defaults.
SLOTS_FILE, VM_MEM_FILE, STAGGER_FILE = "slots", "vm_mem_min_gb", "stagger_s"
SLOTS_MAX = 8
VM_MEM_MIN_GB = 6.5
STAGGER_S = 120.0
ENTRY_MUTEX_WAIT_S = 60.0


# ---------------------------------------------------------------- logging
def now_utc() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def log_event(event: str, lane_dir: str = LANE_DIR, **fields) -> dict:
    """Append one JSON line to <lane>/heavy.log (and echo it to stderr)."""
    rec = {"t": now_utc(), "ev": event, "pid": os.getpid(), "host": socket.gethostname()}
    rec.update(fields)
    line = json.dumps(rec, sort_keys=False, default=str)
    os.makedirs(lane_dir, exist_ok=True)
    fd = os.open(os.path.join(lane_dir, "heavy.log"), os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o644)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX)
        os.write(fd, (line + "\n").encode())
    finally:
        os.close(fd)
    if os.environ.get("SP_LANE_QUIET") != "1":
        print(f"[spheavy] {event}: {line}", file=sys.stderr, flush=True)
    return rec


# ---------------------------------------------------------------- processes
def bracketed(pattern: str) -> str:
    """The pgrep pattern that matches `pattern` in other command lines but not its own
    text: the first letter in brackets, every '.' as '[.]' ('tp_findability.py' ->
    '[t]p_findability[.]py')."""
    out, done = [], False
    for ch in pattern:
        if ch == ".":
            out.append("[.]")
        elif not done and ch.isalnum():
            out.append(f"[{ch}]")
            done = True
        elif ch in "^$*+?()[]{}|\\":
            out.append("\\" + ch)
        else:
            out.append(ch)
    return "".join(out)


def process_parents() -> dict[int, int]:
    r = subprocess.run(["ps", "-axo", "pid=,ppid="], capture_output=True, text=True, check=False)
    parent = {}
    for line in r.stdout.splitlines():
        parts = line.split()
        if len(parts) >= 2 and parts[0].isdigit() and parts[1].isdigit():
            parent[int(parts[0])] = int(parts[1])
    return parent


def ancestors(pid: int, parent: dict[int, int] | None = None) -> set[int]:
    parent = process_parents() if parent is None else parent
    out, p = set(), pid
    while p and p not in out and p > 1:
        out.add(p)
        p = parent.get(p, 0)
    return out


def pid_alive(pid: int) -> bool:
    try:
        os.kill(int(pid), 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    return True


def legacy_running(patterns=LEGACY_PATTERNS, exclude: set[int] | None = None) -> list[dict]:
    """Processes whose command line matches a legacy pattern (bracketed pgrep form),
    excluding `exclude` (default: this process and its ancestors)."""
    if exclude is None:
        exclude = ancestors(os.getpid())
    found = []
    for pat in patterns:
        r = subprocess.run(["pgrep", "-lf", bracketed(pat)], capture_output=True, text=True, check=False)
        for line in r.stdout.splitlines():
            pid_s, _, cmd = line.strip().partition(" ")
            if not pid_s.isdigit() or int(pid_s) in exclude:
                continue
            found.append({"kind": "legacy", "pattern": pat, "pid": int(pid_s), "cmd": cmd[:240]})
    return found


_DOCKER_GONE = (("no such container", "container-absent"), ("is not running", "container-stopped"),
                ("cannot connect to the docker daemon", "daemon-down"),
                ("docker daemon is not running", "daemon-down"))


def docker_running(container: str = DOCKER_CONTAINER, procs=DOCKER_PROCS, timeout: float = 30.0) -> dict:
    """{'busy': bool, 'state': ..., 'procs': [...]} from ps INSIDE the container.
    A missing CLI, a stopped daemon or an absent container cannot run cmsRun (not busy,
    state recorded); any other failure is treated as busy (unknown is not idle)."""
    if not shutil.which("docker"):
        return {"busy": False, "state": "no-docker-cli", "procs": []}
    try:
        r = subprocess.run(["docker", "exec", container, "ps", "-C", ",".join(procs), "-o", "pid=,etime=,args="],
                           capture_output=True, text=True, timeout=timeout, check=False)
    except subprocess.TimeoutExpired:
        return {"busy": True, "state": "unknown: docker exec timed out", "procs": []}
    out, err = r.stdout.strip(), r.stderr.strip()
    if out:
        return {"busy": True, "state": "running", "procs": [ln.strip()[:200] for ln in out.splitlines()]}
    if r.returncode in (0, 1) and not err:
        return {"busy": False, "state": "idle", "procs": []}
    low = err.lower()
    for key, state in _DOCKER_GONE:
        if key in low:
            return {"busy": False, "state": state, "procs": []}
    return {"busy": True, "state": f"unknown: rc={r.returncode} {err[:200]}", "procs": []}


def container_names(timeout: float = 30.0) -> tuple[list[str] | None, str]:
    """(names of the running containers, state); None when Docker cannot tell."""
    if not shutil.which("docker"):
        return [], "no-docker-cli"
    try:
        r = subprocess.run(["docker", "ps", "--format", "{{.Names}}"], capture_output=True, text=True,
                           timeout=timeout, check=False)
    except subprocess.TimeoutExpired:
        return None, "unknown: docker ps timed out"
    if r.returncode == 0:
        return r.stdout.split(), "ok"
    low = r.stderr.lower()
    if "daemon" in low and ("cannot connect" in low or "is not running" in low):
        return [], "daemon-down"
    return None, f"unknown: rc={r.returncode} {r.stderr.strip()[:200]}"


def container_procs(container: str, procs=DOCKER_PROCS, timeout: float = 30.0) -> dict:
    """{'state', 'procs': [{pid, comm, etime, args}]} of the cmsRun and scram processes inside one container.
    A container without ps (no-ps) or gone since the listing has none; any other failure is 'unknown: ...'."""
    try:
        r = subprocess.run(["docker", "exec", container, "ps", "-C", ",".join(procs), "-o", "pid=,comm=,etime=,args="],
                           capture_output=True, text=True, timeout=timeout, check=False)
    except subprocess.TimeoutExpired:
        return {"state": "unknown: docker exec timed out", "procs": []}
    out, err = r.stdout.strip(), r.stderr.strip()
    rows = []
    for ln in out.splitlines():
        parts = ln.split(None, 3)
        if len(parts) >= 3 and parts[0].isdigit():
            rows.append({"pid": int(parts[0]), "comm": parts[1], "etime": parts[2],
                         "args": (parts[3] if len(parts) > 3 else "")[:200]})
    if rows and len(rows) == len(out.splitlines()):
        return {"state": "running", "procs": rows}
    if not out and r.returncode in (0, 1) and not err:
        return {"state": "idle", "procs": []}
    low = err.lower()
    for key, state in _DOCKER_GONE + (("executable file not found", "no-ps"),):
        if key in low and not out:
            return {"state": state, "procs": []}
    return {"state": f"unknown: rc={r.returncode} {(err or out)[:200]}", "procs": rows}


def vm_available_gb(container: str, timeout: float = 30.0) -> float | None:
    """MemAvailable of the Docker VM, read in one container (every container shares the VM's kernel), in GB."""
    try:
        r = subprocess.run(["docker", "exec", container, "cat", "/proc/meminfo"], capture_output=True, text=True,
                           timeout=timeout, check=False)
    except subprocess.TimeoutExpired:
        return None
    m = re.search(r"^MemAvailable:\s+(\d+)\s*kB", r.stdout, re.M)
    return int(m.group(1)) / 2**20 if m else None


def docker_census(timeout: float = 30.0) -> dict:
    """cmsRun and scram processes in every running container, plus the Docker VM's available memory."""
    names, state = container_names(timeout)
    out = {"state": state, "containers": {}, "cmsRun": 0, "scram": 0, "unknown": [], "vm_available_gb": None,
           "vm_from": None}
    if names is None:
        out["unknown"].append("docker ps")
        return out
    for c in names:
        p = container_procs(c, timeout=timeout)
        out["containers"][c] = p
        if p["state"].startswith("unknown"):
            out["unknown"].append(c)
        n_cms = p["cmsRun"] = sum(1 for x in p["procs"] if x["comm"] == "cmsRun")
        out["cmsRun"] += n_cms
        out["scram"] += len(p["procs"]) - n_cms
        if out["vm_available_gb"] is None and p["state"] in ("idle", "running"):
            gb = vm_available_gb(c, timeout)
            if gb is not None:
                out["vm_available_gb"], out["vm_from"] = round(gb, 2), c
    return out


# ---------------------------------------------------------------- resources
def mem_free_pct() -> int | None:
    try:
        r = subprocess.run(["memory_pressure"], capture_output=True, text=True, timeout=30, check=False)
    except (OSError, subprocess.TimeoutExpired):
        return None
    m = re.search(r"free percentage:\s*(\d+)%", r.stdout)
    return int(m.group(1)) if m else None


def swap_used_mb() -> float | None:
    r = subprocess.run(["sysctl", "-n", "vm.swapusage"], capture_output=True, text=True, check=False)
    m = re.search(r"used\s*=\s*([\d.]+)M", r.stdout)
    return float(m.group(1)) if m else None


def disk_free_gb(path: str) -> float:
    p = path
    while p and not os.path.exists(p):
        p = os.path.dirname(p)
    return shutil.disk_usage(p or "/").free / 2**30


def resources(disk_paths=("/",)) -> dict:
    return {"mem_free_pct": mem_free_pct(), "swap_used_mb": swap_used_mb(),
            "disk_free_gb": {p: round(disk_free_gb(p), 1) for p in disk_paths}}


# ---------------------------------------------------------------- policy + scan
class Policy:
    """What a launch waits for. Every check can be switched off only explicitly."""

    def __init__(self, patterns=LEGACY_PATTERNS, docker=True, container=DOCKER_CONTAINER,
                 mem_min_free_pct=MEM_MIN_FREE_PCT, disk_min_gb=DISK_MIN_GB, disk_paths=("/",),
                 swap_max_mb=None, on_busy="wait", poll_s=60.0, max_wait_s=None):
        self.patterns = tuple(patterns)
        self.docker = docker
        self.container = container
        self.mem_min_free_pct = mem_min_free_pct
        self.disk_min_gb = disk_min_gb
        self.disk_paths = tuple(disk_paths)
        self.swap_max_mb = swap_max_mb
        self.on_busy = on_busy
        self.poll_s = poll_s
        self.max_wait_s = max_wait_s

    def as_dict(self) -> dict:
        return dict(self.__dict__)


def _resource_blockers(policy: Policy, snap: dict) -> list[dict]:
    res = resources(policy.disk_paths)
    snap["resources"] = res
    blockers = []
    if policy.mem_min_free_pct is not None:
        mf = res["mem_free_pct"]
        if mf is None or mf < policy.mem_min_free_pct:
            blockers.append({"kind": "memory", "free_pct": mf, "min_pct": policy.mem_min_free_pct})
    if policy.disk_min_gb is not None:
        for p, gb in res["disk_free_gb"].items():
            if gb < policy.disk_min_gb:
                blockers.append({"kind": "disk", "path": p, "free_gb": gb, "min_gb": policy.disk_min_gb})
    if policy.swap_max_mb is not None and (res["swap_used_mb"] or 0) > policy.swap_max_mb:
        blockers.append({"kind": "swap", "used_mb": res["swap_used_mb"], "max_mb": policy.swap_max_mb})
    return blockers


def scan(policy: Policy, exclude: set[int] | None = None) -> tuple[list[dict], dict]:
    """(blockers, snapshot). An empty blocker list means the lane may be entered."""
    blockers = legacy_running(policy.patterns, exclude) if policy.patterns else []
    snap: dict = {}
    if policy.docker:
        d = docker_running(policy.container)
        snap["docker"] = d
        if d["busy"]:
            blockers.append({"kind": "docker", "container": policy.container, "state": d["state"],
                             "procs": d["procs"]})
    blockers += _resource_blockers(policy, snap)
    return blockers, snap


def scan_slots(policy: Policy, mode: str, cfg: dict, exclude: set[int] | None = None,
               held: list[dict] | None = None, pending: dict | None = None,
               recent_from: list[dict] | None = None) -> tuple[list[dict], dict]:
    """(blockers, snapshot) in a lane of N = cfg['slots'] >= 2, for a 'shared' (cmsRun) or an 'exclusive' job.
    `held`: the slots other jobs hold (held_slots); `pending`: the waiting exclusive job, if any; `recent_from`:
    the holders the spacing rule looks at (default `held`). Legacy processes count against N for a shared job
    and block an exclusive one."""
    n = cfg["slots"]
    snap: dict = {"slots": n, "config": cfg}
    legacy = legacy_running(policy.patterns, exclude) if policy.patterns else []
    blockers = list(legacy) if mode == "exclusive" else []
    n_cmsrun = 0
    if policy.docker:
        d = docker_census()
        snap["docker"] = d
        if d["unknown"]:
            blockers.append({"kind": "docker", "state": "unknown", "containers": d["unknown"],
                             "detail": {c: d["containers"].get(c, {}).get("state") for c in d["unknown"]}})
        procs = [(p["comm"], f"{c}: {p['pid']} {p['comm']} {p['etime']} {p['args']}")
                 for c, v in d["containers"].items() for p in v["procs"]]
        if mode == "exclusive":
            if procs:
                blockers.append({"kind": "docker", "state": "running", "procs": [t for _, t in procs]})
        else:
            if d["scram"]:
                blockers.append({"kind": "docker-scram", "procs": [t for c, t in procs if c != "cmsRun"]})
            n_cmsrun = d["cmsRun"]
            vm = d["vm_available_gb"]
            if d["containers"] and (vm is None or vm < cfg["vm_mem_min_gb"]):
                blockers.append({"kind": "vm-memory", "available_gb": vm, "min_gb": cfg["vm_mem_min_gb"],
                                 "read_in": d["vm_from"]})
    if mode == "shared":
        held = held or []
        occupied = occupancy(held, snap["docker"]["containers"] if policy.docker else {}) + len(legacy)
        snap["occupancy"] = {"occupied": occupied, "held_slots": [h["slot"] for h in held], "cmsRun": n_cmsrun,
                             "legacy": len(legacy)}
        if occupied >= n:
            blockers.append({"kind": "slots", "occupied": occupied, "slots": n, "cmsRun": n_cmsrun,
                             "held": [_holder_brief(h) for h in held], "legacy": legacy})
        if pending:
            blockers.append({"kind": "exclusive-pending", "waiting": pending})
        now_ns = time.time_ns()
        recent = [h for h in (held if recent_from is None else recent_from)
                  if now_ns - int((h.get("record") or {}).get("acquired_ns") or 0) < cfg["stagger_s"] * 1e9]
        if recent:
            blockers.append({"kind": "stagger", "stagger_s": cfg["stagger_s"],
                             "recent": [_holder_brief(h) for h in recent]})
    blockers += _resource_blockers(policy, snap)
    return blockers, snap


def occupancy(held: list[dict], containers: dict) -> int:
    """Occupied slots: per container the larger of the slots held by jobs there and its cmsRun processes (a job
    between two cmsRun runs, or a cmsRun outside the lane, each occupies one); a slot whose container is not known
    may account for a cmsRun no slot of its container accounts for. Not seen: a slot job without a cmsRun beside a
    cmsRun outside the lane in the SAME container (counted once)."""
    by_c: dict = {}
    unknown = 0
    for h in held:
        c = (h.get("record") or {}).get("container")
        if c:
            by_c[c] = by_c.get(c, 0) + 1
        else:
            unknown += 1
    cms = {c: (v or {}).get("cmsRun", 0) for c, v in containers.items()}
    names = set(by_c) | set(cms)
    known = sum(max(by_c.get(c, 0), cms.get(c, 0)) for c in names)
    excess = sum(max(0, cms.get(c, 0) - by_c.get(c, 0)) for c in names)
    return known + max(0, unknown - excess)


def _signature(blockers: list[dict]) -> str:
    return json.dumps(sorted((b["kind"], b.get("pattern", ""), b.get("pid", 0), b.get("state", ""))
                             for b in blockers))


# ---------------------------------------------------------------- slots configuration
def _read_number(path: str, cast, lo, hi):
    """(value, problem): (None, None) when the file is absent; (None, why) when it is not a number in [lo, hi]."""
    try:
        with open(path) as f:
            text = f.read().strip()
    except FileNotFoundError:
        return None, None
    except OSError as e:
        return None, f"{os.path.basename(path)}: {e}"
    try:
        v = cast(text)
    except ValueError:
        return None, f"{os.path.basename(path)}: {text[:40]!r} is not a number"
    if not lo <= v <= hi:
        return None, f"{os.path.basename(path)}: {v} outside [{lo}, {hi}]"
    return v, None


def lane_config(lane_dir: str = LANE_DIR) -> dict:
    """N (slots), M (vm_mem_min_gb) and the entry spacing (stagger_s) from the lane directory. An absent file
    gives the default; an unreadable one too, recorded under 'problems' (N = 1: the single lock)."""
    out, problems = {}, []
    for key, fname, cast, lo, hi, default in (("slots", SLOTS_FILE, int, 1, SLOTS_MAX, 1),
                                               ("vm_mem_min_gb", VM_MEM_FILE, float, 0.0, 1024.0, VM_MEM_MIN_GB),
                                               ("stagger_s", STAGGER_FILE, float, 0.0, 3600.0, STAGGER_S)):
        v, why = _read_number(os.path.join(lane_dir, fname), cast, lo, hi)
        out[key] = default if v is None else v
        if why:
            problems.append(why)
    if problems:
        out["problems"] = problems
    return out


def lane_mode(kind: str, cmd: list[str]) -> str:
    """'shared' for a cmsRun job: kind cmssw and a `cmsRun` word in the command (container_job.sh's process name,
    or cmsRun itself). 'exclusive' for everything else, which runs alone as before: `scram` or `build` anywhere
    in the command, also inside a shell string (builds and unit tests), any other process or kind."""
    if kind != "cmssw" or re.search(r"scram|build", " ".join(cmd)):
        return "exclusive"
    return "shared" if "cmsRun" in (os.path.basename(w) for w in cmd) else "exclusive"


def job_container(cmd: list[str]) -> str | None:
    """The container of the command's first `docker exec`, or None."""
    for i in range(len(cmd) - 1):
        if os.path.basename(cmd[i]) == "docker" and cmd[i + 1] == "exec":
            j = i + 2
            while j < len(cmd) and cmd[j].startswith("-"):
                takes_value = cmd[j] in ("-e", "--env", "-w", "--workdir", "-u", "--user", "--env-file")
                j += 2 if takes_value else 1
            return cmd[j] if j < len(cmd) else None
    return None


# ---------------------------------------------------------------- the locks
class LaneBusy(RuntimeError):
    def __init__(self, blockers):
        super().__init__(f"heavy lane busy: {blockers}")
        self.blockers = blockers


def _try_flock(path: str, op: int) -> int | None:
    """An open descriptor holding flock `op` (LOCK_EX or LOCK_SH) on `path`, or None when it is taken."""
    fd = os.open(path, os.O_RDWR | os.O_CREAT, 0o644)
    try:
        fcntl.flock(fd, op | fcntl.LOCK_NB)
    except BlockingIOError:
        os.close(fd)
        return None
    except BaseException:
        os.close(fd)
        raise
    return fd


def _read_json(path: str) -> dict | None:
    try:
        with open(path) as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def _write_holder(path: str, fd: int, rec: dict) -> None:
    tmp = path + f".tmp{os.getpid()}"
    with open(tmp, "w") as f:
        json.dump(rec, f, indent=1, default=str)
    os.replace(tmp, path)
    os.ftruncate(fd, 0)
    os.pwrite(fd, (json.dumps(rec, default=str) + "\n").encode(), 0)


def _holder_brief(h: dict) -> dict:
    r = h.get("record") or {}
    return {"slot": h.get("slot"), "job_id": r.get("job_id"), "pid": r.get("pid"), "acquired": r.get("acquired")}


class HeavyLock:
    """flock on <lane>/heavy.lock; holder.json says who holds it."""

    slot = "all"

    def __init__(self, lane_dir: str = LANE_DIR):
        self.lane_dir = lane_dir
        os.makedirs(lane_dir, exist_ok=True)
        self.path = os.path.join(lane_dir, "heavy.lock")
        self.holder_path = os.path.join(lane_dir, "holder.json")
        self.fd: int | None = None
        self.token: str | None = None

    @property
    def fds(self) -> list[int]:
        return [] if self.fd is None else [self.fd]

    def held_by_anyone(self) -> bool:
        fd = os.open(self.path, os.O_RDWR | os.O_CREAT, 0o644)
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            return True
        finally:
            os.close(fd)        # closing drops the probe's lock
        return False

    def held_exclusively(self) -> bool:
        """Someone holds heavy.lock exclusively (shared holders -- the slot jobs -- do not count)."""
        fd = _try_flock(self.path, fcntl.LOCK_SH)
        if fd is None:
            return True
        os.close(fd)
        return False

    def holder(self) -> dict | None:
        try:
            with open(self.holder_path) as f:
                h = json.load(f)
        except (OSError, ValueError):
            h = None
        if h is not None:
            h["pid_alive"] = pid_alive(h.get("pid", 0))
            h["lock_held"] = self.held_by_anyone()
        return h

    def try_acquire(self, info: dict) -> bool:
        fd = os.open(self.path, os.O_RDWR | os.O_CREAT, 0o644)
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            os.close(fd)
            return False
        self.fd = fd
        prev = None
        try:
            with open(self.holder_path) as f:
                prev = json.load(f)
        except (OSError, ValueError):
            pass
        if prev:
            log_event("stale-holder-record", self.lane_dir, previous=prev,
                      previous_pid_alive=pid_alive(prev.get("pid", 0)))
        self.token = f"{os.getpid()}-{time.time_ns()}"
        rec = dict(info, pid=os.getpid(), token=self.token, acquired=now_utc(), host=socket.gethostname())
        tmp = self.holder_path + f".tmp{os.getpid()}"
        with open(tmp, "w") as f:
            json.dump(rec, f, indent=1, default=str)
        os.replace(tmp, self.holder_path)
        os.ftruncate(fd, 0)
        os.pwrite(fd, (json.dumps(rec, default=str) + "\n").encode(), 0)
        return True

    def release(self) -> None:
        if self.fd is None:
            return
        try:
            with open(self.holder_path) as f:
                h = json.load(f)
            if h.get("token") == self.token:
                os.remove(self.holder_path)
        except (OSError, ValueError):
            pass
        try:
            fcntl.flock(self.fd, fcntl.LOCK_UN)
        finally:
            os.close(self.fd)
            self.fd = None

    def close_own_descriptor(self) -> None:
        """Close this process's descriptor without unlocking: a child that inherited it
        keeps the lane until it (and every process it handed the descriptor to) exits."""
        if self.fd is not None:
            os.close(self.fd)
            self.fd = None

    def leftover(self) -> bool:
        """After close_own_descriptor: a leftover process of this job still holds the lock (an exclusive holder
        whose holder record is this job's; a later job's exclusive or shared hold does not count)."""
        return self.held_exclusively() and (_read_json(self.holder_path) or {}).get("token") == self.token

    def drop_holder_record(self) -> None:
        if (_read_json(self.holder_path) or {}).get("token") == self.token:
            try:
                os.remove(self.holder_path)
            except OSError:
                pass


class SlotLock:
    """A cmsRun job's place in a lane of N slots: an exclusive flock on the first free <lane>/heavy.<i>.lock
    (i = 1..N) plus a shared flock on <lane>/heavy.lock; holder.<i>.json says who holds slot i."""

    def __init__(self, lane_dir: str = LANE_DIR):
        self.lane_dir = lane_dir
        os.makedirs(lane_dir, exist_ok=True)
        self.path = os.path.join(lane_dir, "heavy.lock")
        self.slot: int | None = None
        self.slot_fd: int | None = None
        self.shared_fd: int | None = None
        self.token: str | None = None

    @property
    def fds(self) -> list[int]:
        return [fd for fd in (self.slot_fd, self.shared_fd) if fd is not None]

    def slot_path(self, i: int) -> str:
        return os.path.join(self.lane_dir, f"heavy.{i}.lock")

    def holder_path(self, i: int | None = None) -> str:
        return os.path.join(self.lane_dir, f"holder.{self.slot if i is None else i}.json")

    def try_acquire(self, info: dict, n_slots: int) -> dict | None:
        """Take the first free slot and the shared flock: None on success, else the blocker."""
        for i in range(1, n_slots + 1):
            fd = _try_flock(self.slot_path(i), fcntl.LOCK_EX)
            if fd is not None:
                break
        else:
            return {"kind": "slots-full", "slots": n_slots,
                    "held": [_holder_brief(h) for h in slot_records(self.lane_dir)]}
        sfd = _try_flock(self.path, fcntl.LOCK_SH)
        if sfd is None:
            os.close(fd)
            return {"kind": "lock", "detail": "heavy.lock is held exclusively (a build, a job launched at N = 1 or "
                                              "a launcher from before the slots)",
                    "holder": HeavyLock(self.lane_dir).holder()}
        self.slot, self.slot_fd, self.shared_fd = i, fd, sfd
        prev = _read_json(self.holder_path())
        if prev:
            log_event("stale-holder-record", self.lane_dir, slot=i, previous=prev,
                      previous_pid_alive=pid_alive(prev.get("pid", 0)))
        self.token = f"{os.getpid()}-{time.time_ns()}"
        rec = dict(info, slot=i, slots=n_slots, pid=os.getpid(), token=self.token, acquired=now_utc(),
                   acquired_ns=time.time_ns(), host=socket.gethostname())
        _write_holder(self.holder_path(), fd, rec)
        return None

    def drop_holder_record(self) -> None:
        if self.slot is not None and (_read_json(self.holder_path()) or {}).get("token") == self.token:
            try:
                os.remove(self.holder_path())
            except OSError:
                pass

    def release(self) -> None:
        if self.slot is None:
            return
        self.drop_holder_record()
        for fd in self.fds:
            try:
                fcntl.flock(fd, fcntl.LOCK_UN)
            finally:
                os.close(fd)
        self.slot_fd = self.shared_fd = None
        self.slot = None

    def close_own_descriptor(self) -> None:
        """Close this process's descriptors without unlocking (see HeavyLock.close_own_descriptor)."""
        for fd in self.fds:
            os.close(fd)
        self.slot_fd = self.shared_fd = None

    def leftover(self) -> bool:
        """After close_own_descriptor: a leftover process of this job still holds its slot."""
        fd = _try_flock(self.slot_path(self.slot), fcntl.LOCK_EX)
        if fd is not None:
            os.close(fd)
            return False
        return (_read_json(self.holder_path()) or {}).get("token") == self.token


def held_slots(lane_dir: str, skip: int | None = None) -> list[dict]:
    """The slots held now (every heavy.<i>.lock, also above the current N), each with its holder record.
    The probe takes a free slot for an instant."""
    out = []
    for p in sorted(glob.glob(os.path.join(lane_dir, "heavy.*.lock"))):
        m = re.fullmatch(r"heavy\.(\d+)\.lock", os.path.basename(p))
        if not m or int(m.group(1)) == skip:
            continue
        fd = _try_flock(p, fcntl.LOCK_EX)
        if fd is not None:
            os.close(fd)
            continue
        i = int(m.group(1))
        rec = _read_json(os.path.join(lane_dir, f"holder.{i}.json"))
        out.append({"slot": i, "record": rec, "pid_alive": pid_alive((rec or {}).get("pid", 0))})
    return out


def slot_records(lane_dir: str) -> list[dict]:
    """The slot holder records on disk, shaped like held_slots, without probing a lock (a record can be stale:
    see pid_alive)."""
    out = []
    for p in sorted(glob.glob(os.path.join(lane_dir, "holder.*.json"))):
        m = re.fullmatch(r"holder\.(\d+)\.json", os.path.basename(p))
        rec = _read_json(p) if m else None
        if rec:
            out.append({"slot": int(m.group(1)), "record": rec, "pid_alive": pid_alive(rec.get("pid", 0))})
    return out


class PendingMark:
    """An exclusive job waiting in a lane of N >= 2 holds an flock on <lane>/heavy.pending.lock; shared jobs do
    not enter while it is held, so overlapping cmsRun jobs cannot starve a build."""

    def __init__(self, lane_dir: str = LANE_DIR):
        self.path = os.path.join(lane_dir, "heavy.pending.lock")
        self.fd: int | None = None

    def hold(self, info: dict) -> None:
        if self.fd is None:
            self.fd = _try_flock(self.path, fcntl.LOCK_EX)
            if self.fd is not None:
                os.ftruncate(self.fd, 0)
                os.pwrite(self.fd, (json.dumps(dict(info, pid=os.getpid(), since=now_utc()), default=str)
                                    + "\n").encode(), 0)

    def drop(self) -> None:
        if self.fd is not None:
            try:
                os.ftruncate(self.fd, 0)
                fcntl.flock(self.fd, fcntl.LOCK_UN)
            finally:
                os.close(self.fd)
                self.fd = None

    @staticmethod
    def waiting(lane_dir: str) -> dict | None:
        """The waiting exclusive job's record, or None. The probe takes the mark for an instant."""
        path = os.path.join(lane_dir, "heavy.pending.lock")
        fd = _try_flock(path, fcntl.LOCK_EX)
        if fd is not None:
            os.close(fd)
            return None
        try:
            with open(path) as f:
                return json.loads(f.readline() or "{}") or {"job_id": None}
        except (OSError, ValueError):
            return {"job_id": None}


def lock_users(lane_dir: str = LANE_DIR, name: str = "heavy.lock") -> list[str]:
    """Processes with the lock file `name` open (lsof), for diagnosing a lock kept by a leftover."""
    path = os.path.join(lane_dir, name)
    if not shutil.which("lsof") or not os.path.exists(path):
        return []
    r = subprocess.run(["lsof", "-F", "pc", path], capture_output=True, text=True, check=False)
    out, cur = [], None
    for line in r.stdout.splitlines():
        if line.startswith("p"):
            cur = line[1:]
        elif line.startswith("c") and cur:
            out.append(f"{cur} {line[1:]}")
    return out


# ---------------------------------------------------------------- entering
def _wait_loop(attempt, policy: Policy, lane_dir: str, job) -> tuple:
    """Call attempt() -> (lock or None, acquired-event fields, blockers, snapshot) until it returns a lock;
    log every new wait (and every 10 minutes), skip and give-up exactly as the single lock always did."""
    t0 = time.time()
    last_sig, last_log, n_wait, seen = None, 0.0, 0, []
    while True:
        lock, fields, blockers, snap = attempt()
        if lock is not None:
            waited = round(time.time() - t0, 1)
            log_event("acquired", lane_dir, job=job, waited_s=waited, polls_waited=n_wait, snapshot=snap, **fields)
            return lock, {"waited_s": waited, "polls_waited": n_wait, "blockers_seen": [b for _, b in seen],
                          "snapshot_at_entry": snap, **fields}
        if policy.on_busy == "skip":
            log_event("skip", lane_dir, job=job, blockers=blockers, snapshot=snap)
            raise LaneBusy(blockers)
        sig = _signature(blockers)
        if sig not in [s for s, _ in seen]:
            seen.append((sig, blockers))
        if sig != last_sig or time.time() - last_log > 600:
            log_event("wait", lane_dir, job=job, waited_s=round(time.time() - t0, 1), blockers=blockers)
            last_sig, last_log = sig, time.time()
        if policy.max_wait_s is not None and time.time() - t0 > policy.max_wait_s:
            log_event("give-up", lane_dir, job=job, waited_s=round(time.time() - t0, 1), blockers=blockers)
            raise LaneBusy(blockers)
        n_wait += 1
        time.sleep(policy.poll_s)


def _attempt_single(lock: HeavyLock, info: dict, policy: Policy, lane_dir: str, exclude, job):
    """One try at the single lock: scan, take heavy.lock, re-check every blocker with it held."""
    blockers, snap = scan(policy, exclude)
    if not blockers:
        if lock.try_acquire(info):
            blockers, snap = scan(policy, exclude)        # re-check with the lock held
            if not blockers:
                return True, blockers, snap
            lock.release()
            log_event("recheck-blocked", lane_dir, job=job, blockers=blockers)
        else:
            blockers = [{"kind": "lock", "holder": lock.holder()}]
    return False, blockers, snap


def _entry_mutex(lane_dir: str, wait_s: float = ENTRY_MUTEX_WAIT_S) -> int | None:
    path, t_end = os.path.join(lane_dir, "heavy.entry.lock"), time.time() + wait_s
    while True:
        fd = _try_flock(path, fcntl.LOCK_EX)
        if fd is not None or time.time() > t_end:
            return fd
        time.sleep(0.2)


def enter(info: dict, policy: Policy, lane_dir: str = LANE_DIR, mode: str = "exclusive",
          exclude: set[int] | None = None) -> tuple:
    """Wait until no blocker is present, take the lock, re-check every blocker with the lock held; return
    (lock, wait statistics). Raises LaneBusy under on_busy='skip' (or when max_wait_s runs out). Every wait,
    re-check, skip and acquisition is logged. N is read from <lane>/slots at every attempt: N = 1 is the
    single lock for every job; at N >= 2 a 'shared' (cmsRun) job gets a SlotLock and an 'exclusive' one the
    whole lane (a HeavyLock)."""
    job = info.get("job_id")
    single, pending = HeavyLock(lane_dir), PendingMark(lane_dir)

    def attempt():
        cfg = lane_config(lane_dir)
        n = cfg["slots"]
        if n == 1:
            pending.drop()
            ok, blockers, snap = _attempt_single(single, dict(info, slot="all", slots=1), policy, lane_dir,
                                                 exclude, job)
            return (single if ok else None), {"slot": "all", "slots": 1}, blockers, snap
        fields = {"slots": n, "config": cfg}
        if mode == "exclusive":
            if policy.on_busy != "skip":
                pending.hold(info)
            blockers, snap = scan_slots(policy, "exclusive", cfg, exclude)
            if not blockers:
                if single.try_acquire(dict(info, slot="all", slots=n)):
                    blockers, snap = scan_slots(policy, "exclusive", cfg, exclude)   # re-check with the lock held
                    if not blockers:
                        pending.drop()
                        return single, dict(fields, slot="all"), blockers, snap
                    single.release()
                    log_event("recheck-blocked", lane_dir, job=job, slot="all", blockers=blockers)
                else:
                    blockers = [{"kind": "lock", "holder": single.holder(),
                                 "slot_records": [_holder_brief(h) for h in slot_records(lane_dir)]}]
            return None, fields, blockers, snap
        # a shared job: a cheap scan without locks, then the decision under the entry mutex with the locks held
        blockers, snap = scan_slots(policy, "shared", cfg, exclude, pending=PendingMark.waiting(lane_dir),
                                    recent_from=[h for h in slot_records(lane_dir) if h["pid_alive"]])
        if blockers:
            return None, fields, blockers, snap
        mfd = _entry_mutex(lane_dir)
        if mfd is None:
            return None, fields, [{"kind": "entry-mutex", "detail": "another launcher is deciding"}], snap
        try:
            lock = SlotLock(lane_dir)
            b = lock.try_acquire(info, n)
            if b is not None:
                return None, fields, [b], snap
            blockers, snap = scan_slots(policy, "shared", cfg, exclude, held=held_slots(lane_dir, skip=lock.slot),
                                        pending=PendingMark.waiting(lane_dir))
            if blockers:
                lock.release()
                log_event("recheck-blocked", lane_dir, job=job, blockers=blockers)
                return None, fields, blockers, snap
            return lock, dict(fields, slot=lock.slot), blockers, snap
        finally:
            os.close(mfd)

    try:
        return _wait_loop(attempt, policy, lane_dir, job)
    finally:
        pending.drop()
