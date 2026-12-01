"""Mocked controls for the v1-olmo pod launcher and combined adjudicator.

A stub child (a script named run_screen_olmo.py in a temporary directory, steered by STUB_MODE) stands in for
the screen; nothing here touches a model or a GPU. The child's own raw audit is replaced by a recorder so that
the external checks are tested in isolation; the raw audit itself is tested in check_screen_olmo.py.
Run: D:/ic-data/venv-olmo3/Scripts/python.exe -B pilot/screen_olmo/check_launch_pod.py
"""

from datetime import datetime, timedelta, timezone
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "screen"), str(HERE.parent)]

import adjudicate_pod as ad
import launch_pod as lp
import run_screen_olmo

PASSED = []

STUB = r'''
import hashlib, json, os, sys, time
from pathlib import Path
out = Path(sys.argv[sys.argv.index("--output") + 1])
mode = os.environ["STUB_MODE"]
if mode == "crash":
    sys.exit(1)
if mode == "sleep":
    out.mkdir(); (out / "manifest.json").write_text("{}"); time.sleep(30)
out.mkdir()
(out / "manifest.json").write_text(json.dumps({"stub": mode}))
if mode == "guard":
    (out / "resource-stop.json").write_text(json.dumps({"reason": "gpu_memory_floor"})); sys.exit(75)
if mode == "bare75":
    sys.exit(75)
if mode == "fault":
    (out / "guard-fault.json").write_text(json.dumps({"error": "x"})); sys.exit(70)
(out / "summary.json").write_text(json.dumps({"elapsed_scoring_seconds": 0.01}))
digest = hashlib.sha256((out / "manifest.json").read_bytes()).hexdigest()
print(json.dumps({"manifest_sha256": digest, "status": "completed"}, indent=1))
'''


def check(name, condition):
    if not condition:
        raise AssertionError(name)
    PASSED.append(name)


def reject(name, operation, errors=(SystemExit, ValueError)):
    try:
        operation()
    except errors:
        PASSED.append(name)
    else:
        raise AssertionError(name + " accepted")


def repo(tmp, frozen=True):
    root = Path(tmp) / ("repo" if frozen else "draft")
    (root / "docs").mkdir(parents=True)
    status = "**Status: frozen before neural inference.**" if frozen else "**Status: draft.**"
    protocol = root / "docs/addendum.md"
    protocol.write_text(f"# Addendum\n\n1 December 2026. {status} Text.\n", encoding="utf-8")
    for cmd in (["init", "-q"], ["add", "."], ["commit", "-qm", "x"]):
        subprocess.run(["git", "-c", "user.email=t@t", "-c", "user.name=t", *cmd], cwd=root, check=True)
    return root, protocol


def main():
    audited = []
    run_screen_olmo.audit = lambda output, digest, **kw: audited.append((output.name, digest, kw)) or {"status": "completed"}
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        root, protocol = repo(tmp)
        child = tmp / "stubchild" / "run_screen_olmo.py"
        child.parent.mkdir()
        child.write_text(STUB, encoding="utf-8")
        future = (datetime.now(timezone.utc) + timedelta(hours=2)).isoformat()

        def setup(name):
            base = tmp / name
            base.mkdir()
            return (base / "screen", base / "screen-attempt2")

        def run(attempts, index, mode, deadline=future, **extra):
            os.environ["STUB_MODE"] = mode
            out = attempts[index]
            cmd = [sys.executable, "-B", str(child), "--model-dir", str(tmp / "model"), "--output", str(out)]
            return lp.launch(out, tmp / "model", deadline, command=cmd, attempts=attempts, root=root,
                             protocol=protocol, **extra)

        # success, then adjudication
        a = setup("success")
        rec = run(a, 0, "ok")
        check("success_record_complete", set(rec) == lp.RECORD_KEYS and rec["exit_code"] == 0 and rec["timed_out"] is False)
        check("success_captured_equals_retained", rec["captured_manifest_sha256"] == lp.sha(a[0] / "manifest.json")
              == rec["manifest_sha256_at_exit"])
        check("success_inventory_bound", rec["output_inventory"] == lp.inventory(a[0]))
        check("success_child_env_pinned", rec["environment"]["child_env"] == lp.CHILD_ENV
              and lp.CHILD_ENV["OMP_NUM_THREADS"] == "4" and lp.CHILD_ENV["CUBLAS_WORKSPACE_CONFIG"] == ":4096:8")
        result = ad.adjudicate(a, tmp / "model")
        check("adjudicate_success", result["external"]["final_attempt"] == 1 and audited[-1][1] == rec["captured_manifest_sha256"])
        reject("attempt1_reuse_refused", lambda: run(a, 0, "ok"))
        reject("attempt2_after_success_refused", lambda: run(a, 1, "ok"))

        # adjudication failures on a completed attempt
        for name, mutate in (
                ("console_edit", lambda o: lp.log_path(o).write_text("edited", encoding="utf-8")),
                ("output_edit", lambda o: (o / "summary.json").write_text("{}", encoding="utf-8")),
                ("extra_sibling", lambda o: o.with_name(o.name + "-stray.txt").write_text("x", encoding="utf-8")),
                ("deleted_exit_record", lambda o: lp.exit_path(o).unlink())):
            b = setup(f"adj-{name}")
            run(b, 0, "ok")
            mutate(b[0])
            reject(f"adjudicate_rejects_{name}", lambda b=b: ad.adjudicate(b, tmp / "model"))
        b = setup("adj-slow-scoring")
        rec_b = run(b, 0, "ok")
        (b[0] / "summary.json").write_text(json.dumps({"elapsed_scoring_seconds": 1e6}), encoding="utf-8")
        record = json.loads(lp.exit_path(b[0]).read_text(encoding="utf-8"))
        record["output_inventory"] = lp.inventory(b[0])
        lp.exit_path(b[0]).write_text(json.dumps(record), encoding="utf-8")
        reject("adjudicate_rejects_scoring_beyond_lifetime", lambda: ad.adjudicate(b, tmp / "model"))

        # resource-only stop, retained partial output, attempt 2
        c = setup("guard")
        rec = run(c, 0, "guard")
        check("guard_stop_recorded", rec["exit_code"] == 75 and rec["captured_manifest_sha256"] is None
              and rec["stop_records"]["resource-stop.json"]["reason"] == "gpu_memory_floor"
              and rec["manifest_sha256_at_exit"] == lp.sha(c[0] / "manifest.json"))
        reject("adjudicate_incomplete_attempt1_not_interpreted", lambda: ad.adjudicate(c, tmp / "model"))
        second = run(c, 1, "ok")
        check("attempt2_after_guard_runs", second["attempt"] == 2 and second["exit_code"] == 0)
        check("adjudicate_attempt2", ad.adjudicate(c, tmp / "model")["external"]["attempt1_stop"]["resource-stop.json"]["reason"]
              == "gpu_memory_floor")
        reject("attempt2_reuse_refused", lambda: run(c, 1, "ok"))
        shutil.rmtree(c[0])
        reject("adjudicate_rejects_deleted_attempt1_output", lambda: ad.adjudicate(c, tmp / "model"))

        for name, mode in (("crash", "crash"), ("fault", "fault"), ("bare75", "bare75")):
            d = setup(f"no-retry-{name}")
            run(d, 0, mode)
            reject(f"attempt2_after_{name}_refused", lambda d=d: run(d, 1, "ok"))
            check(f"attempt2_after_{name}_launched_nothing", not lp.log_path(d[1]).exists() and not d[1].exists())

        e = setup("partial-deleted")
        run(e, 0, "guard")
        (e[0] / "manifest.json").unlink()
        reject("attempt2_after_deleted_partial_refused", lambda: run(e, 1, "ok"))
        f = setup("console-changed")
        run(f, 0, "guard")
        lp.log_path(f[0]).write_text("edited", encoding="utf-8")
        reject("attempt2_after_console_change_refused", lambda: run(f, 1, "ok"))
        g = setup("sources-changed")
        rec = run(g, 0, "guard")
        changed = dict(rec["sources_sha256"]); changed[next(iter(changed))] = "0" * 64
        reject("attempt2_changed_sources_refused", lambda: ad.validate_attempt1(g, rec["commit"], changed))
        reject("attempt2_changed_commit_refused", lambda: ad.validate_attempt1(g, "f" * 40, rec["sources_sha256"]))

        # session deadline: refuse when too little remains; shorten the backstop; time out
        h = setup("deadline")
        soon = (datetime.now(timezone.utc) + timedelta(seconds=lp.EXPORT_RESERVE + lp.MIN_CHILD_SECONDS - 60)).isoformat()
        reject("deadline_refuses_attempt_without_room", lambda: run(h, 0, "ok", deadline=soon))
        check("deadline_refusal_launched_nothing", not lp.log_path(h[0]).exists())
        reject("deadline_requires_utc_offset", lambda: run(h, 0, "ok", deadline="2026-12-01T12:00:00"))
        mid = (datetime.now(timezone.utc) + timedelta(seconds=lp.EXPORT_RESERVE + 2400)).isoformat()
        rec = run(h, 0, "ok", deadline=mid)
        check("deadline_shortens_backstop", 2300 <= rec["timeout_seconds"] < lp.TIMEOUT)
        saved = (lp.EXPORT_RESERVE, lp.MIN_CHILD_SECONDS)
        lp.EXPORT_RESERVE, lp.MIN_CHILD_SECONDS = 0, 1
        k = setup("timeout")
        rec = run(k, 0, "sleep", deadline=(datetime.now(timezone.utc) + timedelta(seconds=3)).isoformat())
        lp.EXPORT_RESERVE, lp.MIN_CHILD_SECONDS = saved
        check("timeout_recorded_and_reaped", rec["timed_out"] is True and rec["child_reaped"] is True
              and rec["captured_manifest_sha256"] is None and rec["elapsed_seconds"] < 20)

        # refusals before spawning
        m = setup("names")
        reject("unfixed_output_name_refused", lambda: lp.launch(tmp / "elsewhere", tmp / "model", future,
                                                                attempts=m, root=root, protocol=protocol))
        draft_root, draft_protocol = repo(tmp, frozen=False)
        reject("unfrozen_addendum_refused", lambda: lp.launch(m[0], tmp / "model", future, attempts=m,
                                                             root=draft_root, protocol=draft_protocol))
        (root / "dirty.txt").write_text("x", encoding="utf-8")
        reject("dirty_tree_refused", lambda: run(m, 0, "ok"))
        check("refusals_launch_nothing", not lp.log_path(m[0]).exists() and not lp.exit_path(m[0]).exists())
    print(json.dumps({"passed": len(PASSED), "controls": PASSED}, indent=1))


if __name__ == "__main__":
    main()
