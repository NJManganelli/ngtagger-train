"""The read allowlist of the pilot tagger driver (doc-archive/four-variant-embedding/PLAN.md package 8; the lane guard
sees imports only, not data files): runs a script with an audit hook on every file the process opens for reading.
A read outside the allowed roots is recorded in $PILOT_READ_LOG and, in strict mode, refused (PermissionError).
  python pilot_readguard.py <script.py> [args...]
Allowed: the roots in $PILOT_READ_ALLOW (os.pathsep-separated), the frozen copy ($SP_FROZEN_ROOT) or this script's
repository, the Python environment and installed packages' metadata, the system locations, the temporary directories,
the job directory and the tools' configuration (~/.keras, ~/.matplotlib, ~/.config/mlflow).
$PILOT_READ_MODE: "strict" (default) or "report".
"""
import os
import runpy
import sys
import tempfile


def install():
    real = os.path.realpath
    here = os.path.dirname(os.path.abspath(__file__))
    roots = [p for p in os.environ.get("PILOT_READ_ALLOW", "").split(os.pathsep) if p]
    roots += [os.environ.get("SP_FROZEN_ROOT") or real(os.path.join(here, "..", "..")), os.environ.get("SP_JOB_DIR", ""),
              sys.prefix, sys.base_prefix, sys.exec_prefix, tempfile.gettempdir(), "/tmp", "/private/tmp",
              "/private/var/folders", "/dev", "/etc", "/private/etc", "/usr", "/System", "/Library", "/opt",
              "/private/var/db/timezone"]
    # the tools' own configuration (measured on the development test): keras, matplotlib's font cache, mlflow
    roots += [os.path.expanduser(p) for p in ("~/.keras", "~/.matplotlib", "~/.config/mlflow")]
    allowed = tuple(sorted({real(p) for p in roots if p}))
    strict = os.environ.get("PILOT_READ_MODE", "strict") == "strict"
    log = os.environ.get("PILOT_READ_LOG", "")
    seen = set()

    def inside(path):
        rp = real(path)
        if any(part.endswith((".egg-info", ".dist-info")) for part in rp.split(os.sep)):
            return True                                  # installed packages' metadata (importlib.metadata)
        return any(rp == a or rp.startswith(a + os.sep) for a in allowed)

    def hook(event, args):
        if event != "open" or not args or not isinstance(args[0], (str, bytes, os.PathLike)):
            return
        path, mode = os.fsdecode(args[0]), args[1] if len(args) > 1 else "r"
        if isinstance(mode, str) and any(c in mode for c in "wax") and "+" not in mode:
            return                                       # a write: the allowlist is about what the build reads
        if isinstance(mode, int) and mode & (os.O_WRONLY | os.O_CREAT) and not mode & os.O_RDWR:
            return
        if inside(path):
            return
        if log and path not in seen:
            seen.add(path)
            with open(log, "a") as f:                    # a write: not re-checked
                f.write(f"{os.getpid()} {'REFUSED' if strict else 'outside'} {real(path)}\n")
        if strict:
            raise PermissionError(f"pilot read allowlist: {real(path)} is outside {allowed}")

    sys.addaudithook(hook)


if __name__ == "__main__":
    install()
    script, sys.argv = sys.argv[1], sys.argv[1:]
    sys.path.insert(0, os.path.dirname(os.path.abspath(script)))
    runpy.run_path(script, run_name="__main__")
