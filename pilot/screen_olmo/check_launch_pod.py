"""Mocked controls for the v1-olmo pod launcher: attempt policy, exit records, timeout and refusals.

Stub children stand in for the screen; nothing here touches a model or a GPU.
Run: D:/ic-data/venv-olmo3/Scripts/python.exe -B pilot/screen_olmo/check_launch_pod.py
"""

import json
from pathlib import Path
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE)]

import launch_pod as lp

PASSED = []
DIGEST = "ab" * 32


def check(name, condition):
    if not condition:
        raise AssertionError(name)
    PASSED.append(name)


def reject(name, operation):
    try:
        operation()
    except SystemExit:
        PASSED.append(name)
    else:
        raise AssertionError(name + " accepted")


def stub(code=0, sleep=0.0, digest=True):
    body = "import time, sys; time.sleep(%r); " % sleep
    if digest:
        body += "print('{\\n \"manifest_sha256\": \"%s\",\\n \"status\": \"completed\"\\n}'); " % DIGEST
    body += "sys.exit(%d)" % code
    return [sys.executable, "-c", body]


def repo(tmp, frozen=True):
    root = Path(tmp) / "repo"
    (root / "docs").mkdir(parents=True)
    status = "**Status: frozen before neural inference.**" if frozen else "**Status: draft.**"
    protocol = root / "docs/addendum.md"
    protocol.write_text(f"# Addendum\n\n1 December 2026. {status} Text.\n", encoding="utf-8")
    subprocess.run(["git", "init", "-q"], cwd=root, check=True)
    subprocess.run(["git", "-c", "user.email=t@t", "-c", "user.name=t", "add", "."], cwd=root, check=True)
    subprocess.run(["git", "-c", "user.email=t@t", "-c", "user.name=t", "commit", "-qm", "x"], cwd=root, check=True)
    return root, protocol


def scenario(tmp, name):
    base = Path(tmp) / name
    base.mkdir()
    return (base / "out", base / "out-attempt2")


def main():
    with tempfile.TemporaryDirectory() as tmp:
        root, protocol = repo(tmp)
        kw = dict(root=root, protocol=protocol)

        attempts = scenario(tmp, "success")
        record = lp.launch(attempts[0], Path("model"), command=stub(0), attempts=attempts, **kw)
        check("success_exit_zero", record["exit_code"] == 0 and record["timed_out"] is False)
        check("success_captures_manifest", record["captured_manifest_sha256"] == DIGEST)
        check("success_binds_console", record["console_sha256"] == lp.sha(lp.log_path(attempts[0])))
        check("success_records_sources_and_commit", record["sources_sha256"] == lp.sources() and len(record["commit"]) == 40)
        check("success_exit_record_written", json.loads(lp.exit_path(attempts[0]).read_text(encoding="utf-8")) == record)
        reject("attempt1_reuse_refused", lambda: lp.launch(attempts[0], Path("model"), command=stub(0), attempts=attempts, **kw))
        reject("attempt2_after_success_refused", lambda: lp.launch(attempts[1], Path("model"), command=stub(0), attempts=attempts, **kw))

        attempts = scenario(tmp, "guard")
        record = lp.launch(attempts[0], Path("model"), command=stub(75, digest=False), attempts=attempts, **kw)
        check("guard_exit_recorded", record["exit_code"] == 75 and record["captured_manifest_sha256"] is None)
        second = lp.launch(attempts[1], Path("model"), command=stub(0), attempts=attempts, **kw)
        check("attempt2_after_guard_runs", second["attempt"] == 2 and second["exit_code"] == 0)
        reject("attempt2_reuse_refused", lambda: lp.launch(attempts[1], Path("model"), command=stub(0), attempts=attempts, **kw))

        attempts = scenario(tmp, "timeout")
        record = lp.launch(attempts[0], Path("model"), command=stub(0, sleep=20), timeout=2, attempts=attempts, **kw)
        check("timeout_recorded", record["timed_out"] is True and record["captured_manifest_sha256"] is None
              and record["elapsed_seconds"] < 15 and record["child_reaped"] is True)
        check("attempt2_after_timeout_allowed",
              lp.attempt_allowed(2, attempts, record["commit"], record["sources_sha256"]) is None)

        attempts = scenario(tmp, "crash")
        lp.launch(attempts[0], Path("model"), command=stub(1, digest=False), attempts=attempts, **kw)
        reject("attempt2_after_crash_refused", lambda: lp.launch(attempts[1], Path("model"), command=stub(0), attempts=attempts, **kw))

        attempts = scenario(tmp, "changed")
        record = lp.launch(attempts[0], Path("model"), command=stub(75, digest=False), attempts=attempts, **kw)
        changed = dict(record["sources_sha256"]); changed[next(iter(changed))] = "0" * 64
        reject("attempt2_changed_sources_refused", lambda: lp.attempt_allowed(2, attempts, record["commit"], changed))
        reject("attempt2_changed_commit_refused", lambda: lp.attempt_allowed(2, attempts, "f" * 40, record["sources_sha256"]))
        lp.log_path(attempts[0]).write_text("edited", encoding="utf-8")
        reject("attempt2_changed_console_refused", lambda: lp.attempt_allowed(2, attempts, record["commit"], record["sources_sha256"]))

        attempts = scenario(tmp, "names")
        reject("unfixed_output_name_refused", lambda: lp.launch(Path(tmp) / "elsewhere", Path("model"), command=stub(0), attempts=attempts, **kw))
        draft_root, draft_protocol = repo(Path(tmp) / "draft", frozen=False)
        reject("unfrozen_addendum_refused", lambda: lp.launch(attempts[0], Path("model"), command=stub(0), attempts=attempts,
                                                             root=draft_root, protocol=draft_protocol))
        (root / "dirty.txt").write_text("x", encoding="utf-8")
        reject("dirty_tree_refused", lambda: lp.launch(attempts[0], Path("model"), command=stub(0), attempts=attempts, **kw))
        check("refusals_launch_nothing", not lp.log_path(attempts[0]).exists() and not lp.exit_path(attempts[0]).exists())
    print(json.dumps({"passed": len(PASSED), "controls": PASSED}, indent=1))


if __name__ == "__main__":
    main()
