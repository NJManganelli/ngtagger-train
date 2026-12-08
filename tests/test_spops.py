"""Unit tests of the heavy lane, the frozen copy and the results registry (ngtagger.spops).
The end-to-end launcher scenarios (lock, legacy waits, Docker, known-bads) are in
`python -m ngtagger.spops.selftest`; these need no data, no Docker and no lock."""
import json
import os
import subprocess
import sys

import pytest

from ngtagger.spops import frozen as F
from ngtagger.spops import lane as L
from ngtagger.spops import registry as R


def test_bracketed_patterns():
    assert L.bracketed("tp_findability.py") == "[t]p_findability[.]py"
    assert L.bracketed("tagger_sp/train.py") == "[t]agger_sp/train[.]py"
    assert L.bracketed("train-trackmva") == "[t]rain-trackmva"


def test_enter_rechecks_after_taking_the_lock(tmp_path, monkeypatch):
    """A blocker that appears between the scan and the lock must send the launcher back
    to waiting, with the lock released and a recheck-blocked event logged."""
    calls = {"n": 0}
    blocker = [{"kind": "legacy", "pattern": "x", "pid": 1, "cmd": "x"}]

    def fake_scan(policy, exclude=None):
        calls["n"] += 1
        return ([] if calls["n"] in (1, 3, 4) else blocker), {}

    monkeypatch.setattr(L, "scan", fake_scan)
    monkeypatch.setenv("SP_LANE_QUIET", "1")
    lock, st = L.enter({"job_id": "t"}, L.Policy(poll_s=0.01), str(tmp_path))
    assert st["polls_waited"] == 1 and st["slot"] == "all"
    ev = [json.loads(x)["ev"] for x in open(tmp_path / "heavy.log")]
    assert ev == ["recheck-blocked", "wait", "acquired"]
    lock.release()
    assert not lock.held_by_anyone()


def test_lock_is_exclusive_and_skip_raises(tmp_path, monkeypatch):
    monkeypatch.setattr(L, "scan", lambda policy, exclude=None: ([], {}))
    monkeypatch.setenv("SP_LANE_QUIET", "1")
    a, b = L.HeavyLock(str(tmp_path)), L.HeavyLock(str(tmp_path))
    assert a.try_acquire({"job_id": "a"})
    assert not b.try_acquire({"job_id": "b"})
    with pytest.raises(L.LaneBusy):
        L.enter({"job_id": "b"}, L.Policy(on_busy="skip"), str(tmp_path), "shared")
    a.release()
    assert b.try_acquire({"job_id": "b"})
    b.release()


def test_lane_config_and_mode(tmp_path):
    assert L.lane_config(str(tmp_path)) == {"slots": 1, "vm_mem_min_gb": 6.5, "stagger_s": 120.0}
    (tmp_path / "slots").write_text("3\n")
    (tmp_path / "vm_mem_min_gb").write_text("5")
    c = L.lane_config(str(tmp_path))
    assert (c["slots"], c["vm_mem_min_gb"]) == (3, 5.0) and "problems" not in c
    for bad in ("two", "0", "99", ""):                  # unreadable: the single lock
        (tmp_path / "slots").write_text(bad)
        c = L.lane_config(str(tmp_path))
        assert c["slots"] == 1 and c["problems"]
    job = ["/w/container_job.sh", "cmssw-el9-native-1"]
    assert L.lane_mode("cmssw", job + ["cmsRun", "docker", "exec", "c", "bash", "/work/run_cfgs.sh", "a_cfg.py"]) \
        == "shared"
    assert L.lane_mode("cmssw", job + ["scram", "docker", "exec", "c", "bash", "/work/unit_tests.sh"]) == "exclusive"
    assert L.lane_mode("cmssw", job + ["cmsRun", "docker", "exec", "c", "bash", "/w/build_x.sh"]) == "exclusive"
    assert L.lane_mode("cmssw", job + ["python3", "docker", "exec", "c", "python3", "t.py"]) == "exclusive"
    assert L.lane_mode("build", ["cmsRun", "a_cfg.py"]) == "exclusive"
    assert L.lane_mode("cmssw", job + ["cmsRun", "docker", "exec", "c", "bash", "-lc", "scram b -j8 && cmsRun x.py"]) \
        == "exclusive"
    assert L.job_container(job + ["cmsRun", "docker", "exec", "-e", "A=1", "-w", "/w", "cmssw-el8-native-1", "ls"]) \
        == "cmssw-el8-native-1"
    assert L.job_container(["sleep", "1"]) is None


def test_occupancy_attributes_cmsrun_by_container():
    def held(*cs):
        return [{"record": {"container": c} if c else {}} for c in cs]

    assert L.occupancy(held("el9", "el9"), {"el9": {"cmsRun": 2}, "el8": {"cmsRun": 0}}) == 2
    assert L.occupancy(held("el9"), {"el9": {"cmsRun": 0}, "el8": {"cmsRun": 1}}) == 2      # job between cmsRuns
    assert L.occupancy(held("el9"), {"el9": {"cmsRun": 2}}) == 2                            # a cmsRun outside
    assert L.occupancy(held(None, None), {"el9": {"cmsRun": 1}}) == 2                       # max(slots, cmsRun)
    assert L.occupancy(held(None), {"el9": {"cmsRun": 2}}) == 2
    assert L.occupancy([], {}) == 0


def test_slots_bound_jobs_and_exclude_the_whole_lane_lock(tmp_path, monkeypatch):
    monkeypatch.setenv("SP_LANE_QUIET", "1")
    d = str(tmp_path)
    a, b, c = L.SlotLock(d), L.SlotLock(d), L.SlotLock(d)
    assert a.try_acquire({"job_id": "a"}, 2) is None and b.try_acquire({"job_id": "b"}, 2) is None
    assert (a.slot, b.slot) == (1, 2)
    assert c.try_acquire({"job_id": "c"}, 2)["kind"] == "slots-full"
    whole = L.HeavyLock(d)                              # a build, a job at N = 1, a launcher from before the slots
    assert not whole.try_acquire({"job_id": "build"}) and whole.held_by_anyone() and not whole.held_exclusively()
    assert [h["slot"] for h in L.held_slots(d)] == [1, 2]
    assert [h["slot"] for h in L.held_slots(d, skip=1)] == [2]
    a.release()
    assert c.try_acquire({"job_id": "c"}, 2) is None and c.slot == 1
    b.release()
    c.release()
    assert whole.try_acquire({"job_id": "build"})
    assert L.SlotLock(d).try_acquire({"job_id": "d"}, 2)["kind"] == "lock"
    whole.release()
    assert not [f for f in os.listdir(d) if f.startswith("holder")]


def test_slot_of_a_killed_holder_is_free(tmp_path, monkeypatch):
    monkeypatch.setenv("SP_LANE_QUIET", "1")
    d = str(tmp_path)
    src = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(L.__file__))))
    code = (f"import sys, time; sys.path.insert(0, {src!r}); from ngtagger.spops import lane as L; "
            f"assert L.SlotLock({d!r}).try_acquire({{'job_id': 'x'}}, 2) is None; print('held', flush=True); "
            "time.sleep(60)")
    p = subprocess.Popen([sys.executable, "-c", code], stdout=subprocess.PIPE, env=dict(os.environ, SP_LANE_QUIET="1"))
    try:
        assert p.stdout.readline().strip() == b"held"
        assert [h["slot"] for h in L.held_slots(d)] == [1]
    finally:
        p.kill()
        p.wait()
    assert L.held_slots(d) == []
    s = L.SlotLock(d)
    assert s.try_acquire({"job_id": "y"}, 2) is None and s.slot == 1
    assert [json.loads(x)["ev"] for x in open(tmp_path / "heavy.log")] == ["stale-holder-record"]
    s.release()


def test_pending_mark(tmp_path):
    d = str(tmp_path)
    m = L.PendingMark(d)
    assert L.PendingMark.waiting(d) is None
    m.hold({"job_id": "build"})
    assert L.PendingMark.waiting(d)["job_id"] == "build"
    m.drop()
    assert L.PendingMark.waiting(d) is None


def test_enter_at_two_slots(tmp_path, monkeypatch):
    monkeypatch.setattr(L, "scan_slots", lambda *a, **k: ([], {}))
    monkeypatch.setenv("SP_LANE_QUIET", "1")
    d = str(tmp_path)
    (tmp_path / "slots").write_text("2")
    skip = L.Policy(on_busy="skip")
    a, sa = L.enter({"job_id": "a"}, skip, d, "shared")
    b, _ = L.enter({"job_id": "b"}, skip, d, "shared")
    assert (a.slot, b.slot, sa["slot"], sa["slots"]) == (1, 2, 1, 2)
    with pytest.raises(L.LaneBusy) as e:
        L.enter({"job_id": "c"}, skip, d, "shared")
    assert e.value.blockers[0]["kind"] == "slots-full"
    with pytest.raises(L.LaneBusy) as e:
        L.enter({"job_id": "build"}, skip, d, "exclusive")
    assert e.value.blockers[0]["kind"] == "lock"
    a.release()
    b.release()
    x, sx = L.enter({"job_id": "build"}, skip, d, "exclusive")
    assert x.slot == sx["slot"] == "all"
    with pytest.raises(L.LaneBusy) as e:
        L.enter({"job_id": "c"}, skip, d, "shared")
    assert e.value.blockers[0]["kind"] == "lock"
    x.release()


def _git_repo(tmp_path):
    repo = tmp_path / "repo"
    (repo / "src" / "ngtagger").mkdir(parents=True)
    (repo / "jobdir" / "out").mkdir(parents=True)
    (repo / "src" / "ngtagger" / "__init__.py").write_text("X = 1\n")
    (repo / "jobdir" / "job.py").write_text("print('job')\n")
    run = lambda *a: subprocess.run(["git", "-C", str(repo), *a], check=True, capture_output=True)
    run("init", "-q")
    run("add", "src/ngtagger/__init__.py", "jobdir/job.py")
    run("-c", "user.email=t@t", "-c", "user.name=t", "commit", "-q", "-m", "init")
    (repo / "src" / "ngtagger" / "__init__.py").write_text("X = 2\n")          # dirty tracked file
    (repo / "jobdir" / "helper.py").write_text("Y = 1\n")                      # untracked code
    (repo / "jobdir" / "out" / "big.npz").write_bytes(b"0" * 2000)            # untracked output
    (repo / "jobdir" / "data.txt").write_text("d\n")                           # untracked data
    return repo


def test_frozen_copy_contents_manifest_and_patch(tmp_path):
    repo = _git_repo(tmp_path)
    dest = tmp_path / "job" / "copy"
    man = F.build_copy(str(repo), str(dest), trees=["jobdir"], includes=["jobdir/data.txt"], read_only=False)
    files = {f["path"]: f["origin"] for f in man["files"]}
    assert files["src/ngtagger/__init__.py"] == "tracked-modified"
    assert files["jobdir/job.py"] == "tracked"
    assert files["jobdir/helper.py"] == "untracked-code"
    assert files["jobdir/data.txt"] == "included"
    assert "jobdir/out/big.npz" not in files and man["untracked_left_out"]["count"] == 1
    assert (dest / ".spguard" / "sitecustomize.py").exists()
    assert (dest / "src" / "ngtagger" / "__init__.py").read_text() == "X = 2\n"
    ts = F.tree_state(str(repo), ["jobdir"], str(tmp_path / "job" / "tree.patch"))
    assert ts["state"] == "dirty" and "src/ngtagger/__init__.py" in ts["modified_files"]
    assert "+X = 2" in (tmp_path / "job" / "tree.patch").read_text()
    # the manifest hash moves with any content change
    man2 = F.build_copy(str(repo), str(tmp_path / "c2"), trees=["jobdir"], includes=["jobdir/data.txt"],
                        remove_for_test=["jobdir/helper.py"], read_only=False)
    assert man2["manifest_hash"] != man["manifest_hash"]


def test_data_check_reads_where_the_job_reads(tmp_path):
    repo = _git_repo(tmp_path)
    dest = tmp_path / "copy"
    F.build_copy(str(repo), str(dest), trees=["jobdir"], read_only=False)
    recs, problems = F.check_data([str(repo / "jobdir" / "data.txt")], str(repo), str(dest))
    assert problems and not recs[0]["present"]          # untracked data not included -> refused
    recs, problems = F.check_data([str(repo / "jobdir" / "job.py")], str(repo), str(dest))
    assert not problems and recs[0]["sha256"]


def _entry(i="t.result-one", status="exploratory"):
    return {"id": i, "title": "a result", "values": [{"name": "x", "value": 1.0, "error": 0.1}],
            "status": status, "status_note": "provenance unknown", "bias": "pessimistic: test",
            "provenance": {"known": False}}


def test_registry_one_file_per_result_and_history(tmp_path):
    reg = str(tmp_path / "reg")
    p = R.register(_entry(), reg, job_dir="")
    assert os.path.basename(p) == "t.result-one.json"
    with pytest.raises(R.RegistryError):
        R.register(_entry(), reg, job_dir="")                  # never silently overwritten
    e = R.set_status("t.result-one", "superseded", "replaced by t.result-two", reg, superseded_by="t.result-two")
    assert e["status"] == "superseded" and [h["status"] for h in e["history"]] == ["exploratory", "superseded"]
    assert R.get("t.result-one", reg)["superseded_by"] == ["t.result-two"]


def test_registry_rejects_bad_entries(tmp_path):
    reg = str(tmp_path / "reg")
    for bad in ({**_entry(), "status": "fine"}, {**_entry(), "bias": ""}, {**_entry(), "status_note": ""},
                {**_entry(), "values": []}, {**_entry(), "id": "Bad Id"}):
        with pytest.raises(R.RegistryError):
            R.register(bad, reg, job_dir="")


def test_registry_attaches_launch_time_provenance(tmp_path):
    reg, job = str(tmp_path / "reg"), tmp_path / "job"
    job.mkdir()
    (job / "launch.json").write_text(json.dumps({
        "job_id": "J1", "launched": "t0", "command": ["python", "x.py"], "manifest_hash": "abc",
        "tree_state": {"commit": "c0ffee", "state": "dirty", "patch": "/p/tree.patch", "patch_sha256": "ff",
                       "modified_files": ["a.py"]},
        "data": [{"declared": "in.root", "bytes": 3, "sha256": "aa"}], "prereg": "expect 1"}))
    R.register({**_entry("t.with-job", "valid"), "status_note": ""}, reg, job_dir=str(job))
    prov = R.get("t.with-job", reg)["provenance"]
    assert prov["known"] and prov["commits"]["ngtagger-train"] == "c0ffee" and prov["tree_state"] == "dirty"
    assert prov["inputs"][0]["sha256"] == "aa" and prov["manifest_hash"] == "abc"
