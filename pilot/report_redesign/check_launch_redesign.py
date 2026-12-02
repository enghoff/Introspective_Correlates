"""Mocked controls for the report-redesign pod launcher and combined adjudicator.

A copy of pilot/screen_olmo/check_launch_pod.py with only the module and child names changed, so the same
controls run against the redesign's copies of the launcher and adjudicator.

A stub child (a script named run_redesign.py in a temporary directory, steered by STUB_MODE) stands in for
the census; nothing here touches a model or a GPU. The child's raw audit is replaced by a recorder so that the
external checks are tested in isolation; the raw audit itself is tested in check_screen_olmo.py.
Run: D:/ic-data/venv-olmo3/Scripts/python.exe -B pilot/report_redesign/check_launch_redesign.py
"""

from datetime import datetime, timedelta, timezone
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "screen_olmo"), str(HERE.parent / "screen"), str(HERE.parent)]

import adjudicate_redesign as ad
import launch_redesign as lp
import run_redesign

PASSED = []

STUB = r'''
import hashlib, json, os, sys, time
from pathlib import Path
out = Path(sys.argv[sys.argv.index("--output") + 1])
mode = os.environ["STUB_MODE"]
if mode == "crash":
    sys.exit(1)
out.mkdir()
commit = "0" * 40 if mode == "badcommit" else os.environ["STUB_COMMIT"]
manifest = {"git_commit": commit, "signature": {"executable_sources_sha256": json.loads(os.environ["STUB_SOURCES"]),
                                                "input_sources_sha256": {}}}
(out / "manifest.json").write_text(json.dumps(manifest))
if mode == "sleep":
    time.sleep(30)
if mode == "faultsleep":
    (out / "guard-fault.json").write_text(json.dumps({"error": "x"})); time.sleep(30)
def stop(name, body, code):
    (out / name).write_text(json.dumps(body)); sys.exit(code)
if mode == "guard":
    stop("resource-stop.json", {"reason": "gpu_memory_floor", "measurements": {"gpu_free": 0}}, 75)
if mode == "fakeguard":
    stop("resource-stop.json", {"reason": "gpu_memory_floor", "measurements": {"gpu_free": 10 ** 12}}, 75)
if mode == "fault":
    stop("guard-fault.json", {"error": "x"}, 70)
if mode == "fault75":
    stop("guard-fault.json", {"error": "x"}, 75)
if mode == "bare75":
    sys.exit(75)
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


def edit_record(output, change):
    path = lp.exit_path(output)
    record = json.loads(path.read_text(encoding="utf-8"))
    change(record)
    path.write_text(json.dumps(record), encoding="utf-8")


def main():
    audited = []
    run_redesign.audit = lambda output, digest, **kw: audited.append((output.name, digest, kw)) or {"status": "completed"}
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        root, protocol = repo(tmp)
        child = tmp / "stubchild" / "run_redesign.py"
        child.parent.mkdir()
        child.write_text(STUB, encoding="utf-8")
        os.environ["STUB_COMMIT"] = lp.commit(root)
        os.environ["STUB_SOURCES"] = json.dumps(lp.sources())
        future = (datetime.now(timezone.utc) + timedelta(hours=2)).isoformat()

        def setup(name, preflight=True):
            base = tmp / name
            base.mkdir()
            if preflight is not None:
                (base / lp.PREFLIGHT_NAME).write_text(json.dumps({"passes": preflight, "engineering_only": True, **lp.preflight_identity(),
                                                                  "checks": {}}), encoding="utf-8")
            return (base / "screen", base / "screen-attempt2")

        def run(attempts, index, mode, deadline=future, model="model", interpreter=sys.executable, **extra):
            os.environ["STUB_MODE"] = mode
            out = attempts[index]
            cmd = [interpreter, "-B", str(child), "--model-dir", str(tmp / model), "--output", str(out)]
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
        check("success_preflight_bound", rec["cuda_preflight_sha256"] == lp.sha(lp.preflight_path(a)))
        result = ad.adjudicate(a, tmp / "model")
        check("adjudicate_success", result["external"]["final_attempt"] == 1 and audited[-1][1] == rec["captured_manifest_sha256"])
        reject("attempt1_reuse_refused", lambda: run(a, 0, "ok"))
        reject("attempt2_after_success_refused", lambda: run(a, 1, "ok"))

        # adjudication failures on a completed attempt
        def later(r):
            r["ended_utc"] = (datetime.fromisoformat(r["session_deadline_utc"]) + timedelta(seconds=1)).isoformat()
        for name, mutate in (
                ("console_edit", lambda o: lp.log_path(o).write_text("edited", encoding="utf-8")),
                ("output_edit", lambda o: (o / "summary.json").write_text("{}", encoding="utf-8")),
                ("extra_sibling", lambda o: o.with_name(o.name + "-stray.txt").write_text("x", encoding="utf-8")),
                ("deleted_exit_record", lambda o: lp.exit_path(o).unlink()),
                ("preflight_changed", lambda o: (o.parent / lp.PREFLIGHT_NAME).write_text('{"passes": true}', encoding="utf-8")),
                ("ended_after_deadline", lambda o: edit_record(o, later)),
                ("launcher_identity", lambda o: edit_record(o, lambda r: r.update(launcher_sha256="0" * 64))),
                ("command_changed", lambda o: edit_record(o, lambda r: r["command"].__setitem__(1, "-O")))):
            b = setup(f"adj-{name}")
            run(b, 0, "ok")
            mutate(b[0])
            reject(f"adjudicate_rejects_{name}", lambda b=b: ad.adjudicate(b, tmp / "model"))
        b = setup("adj-badcommit")
        run(b, 0, "badcommit")
        reject("adjudicate_rejects_manifest_commit_mismatch", lambda: ad.adjudicate(b, tmp / "model"))
        b = setup("adj-slow-scoring")
        run(b, 0, "ok")
        (b[0] / "summary.json").write_text(json.dumps({"elapsed_scoring_seconds": 1e6}), encoding="utf-8")
        edit_record(b[0], lambda r: r.update(output_inventory=lp.inventory(b[0])))
        reject("adjudicate_rejects_scoring_beyond_lifetime", lambda: ad.adjudicate(b, tmp / "model"))

        # preflight gating
        p = setup("no-preflight", preflight=None)
        reject("launch_requires_preflight", lambda: run(p, 0, "ok"))
        p = setup("failed-preflight", preflight=False)
        reject("launch_refuses_failed_preflight", lambda: run(p, 0, "ok"))
        check("preflight_refusals_launch_nothing", not lp.log_path(p[0]).exists())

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
        for name, kwargs in (("model_dir", {"model": "model-elsewhere"}),
                             ("interpreter", {"interpreter": str(Path(sys.executable).with_name("other") / "python")}),
                             ("deadline", {"deadline": (datetime.fromisoformat(future) + timedelta(minutes=5)).isoformat()})):
            cc = setup(f"continuity-{name}")
            run(cc, 0, "guard")
            reject(f"attempt2_changed_{name}_prevented_before_spawn", lambda cc=cc, kwargs=kwargs: run(cc, 1, "ok", **kwargs))
            check(f"attempt2_changed_{name}_launched_nothing", not lp.log_path(cc[1]).exists() and not cc[1].exists())
        edit_record(c[1], lambda r: r["environment"].update(nvidia_smi="other GPU"))
        reject("adjudicate_rejects_environment_change_between_attempts", lambda: ad.adjudicate(c, tmp / "model"))
        c2 = setup("guard-deleted")
        run(c2, 0, "guard")
        run(c2, 1, "ok")
        shutil.rmtree(c2[0])
        reject("adjudicate_rejects_deleted_attempt1_output", lambda: ad.adjudicate(c2, tmp / "model"))

        for name, mode in (("crash", "crash"), ("fault", "fault"), ("bare75", "bare75"), ("fault75", "fault75"),
                           ("unbreached_resource_claim", "fakeguard")):
            d = setup(f"no-retry-{name}")
            run(d, 0, mode)
            reject(f"attempt2_after_{name}_refused", lambda d=d: run(d, 1, "ok"))
            check(f"attempt2_after_{name}_launched_nothing", not lp.log_path(d[1]).exists() and not d[1].exists())

        t = setup("stop-record-tamper")
        run(t, 0, "fault75")
        edit_record(t[0], lambda r: r.update(stop_records={"resource-stop.json": {"reason": "gpu_memory_floor",
                                                                                  "measurements": {"gpu_free": 0}}}))
        reject("tampered_stop_records_refused", lambda: run(t, 1, "ok"))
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

        # session deadline
        h = setup("deadline")
        soon = (datetime.now(timezone.utc) + timedelta(seconds=lp.EXPORT_RESERVE + lp.MIN_CHILD_SECONDS - 60)).isoformat()
        reject("deadline_refuses_attempt_without_room", lambda: run(h, 0, "ok", deadline=soon))
        check("deadline_refusal_launched_nothing", not lp.log_path(h[0]).exists())
        reject("deadline_requires_utc_offset", lambda: run(h, 0, "ok", deadline="2026-12-01T12:00:00"))
        base_time = datetime.now(timezone.utc)
        clock = {"t": base_time}
        tight = (base_time + timedelta(seconds=lp.EXPORT_RESERVE + lp.MIN_CHILD_SECONDS + 60)).isoformat()
        real_environment = lp.environment
        def slow_environment():
            clock["t"] += timedelta(seconds=120)
            return real_environment()
        lp.environment = slow_environment
        reject("remaining_recomputed_after_environment", lambda: run(h, 0, "ok", deadline=tight, clock=lambda: clock["t"]))
        lp.environment = real_environment
        check("late_refusal_launched_nothing", not lp.log_path(h[0]).exists())
        mid = (datetime.now(timezone.utc) + timedelta(seconds=lp.EXPORT_RESERVE + 2400)).isoformat()
        rec = run(h, 0, "ok", deadline=mid)
        check("deadline_shortens_backstop", 2300 <= rec["timeout_seconds"] < lp.TIMEOUT
              and rec["timeout_seconds"] <= rec["remaining_seconds_at_spawn"])
        check("adjudicate_accepts_shortened_backstop", ad.adjudicate(h, tmp / "model")["external"]["final_attempt"] == 1)
        saved = (lp.EXPORT_RESERVE, lp.MIN_CHILD_SECONDS)
        lp.EXPORT_RESERVE, lp.MIN_CHILD_SECONDS = 0, 1
        k = setup("timeout")
        rec = run(k, 0, "sleep", deadline=(datetime.now(timezone.utc) + timedelta(seconds=3)).isoformat())
        check("backstop_timeout_is_resource_only", ad.validate_attempt1(k, rec["commit"], rec["sources_sha256"])["timed_out"] is True)
        kf = setup("timeout-with-fault")
        recf = run(kf, 0, "faultsleep", deadline=(datetime.now(timezone.utc) + timedelta(seconds=3)).isoformat())
        reject("timeout_with_guard_fault_not_resource_only",
               lambda: ad.validate_attempt1(kf, recf["commit"], recf["sources_sha256"]))
        lp.EXPORT_RESERVE, lp.MIN_CHILD_SECONDS = saved
        check("timeout_recorded_and_reaped", rec["timed_out"] is True and rec["child_reaped"] is True
              and rec["captured_manifest_sha256"] is None and rec["elapsed_seconds"] < 20)
        kc = setup("crash-marked-timeout")
        run(kc, 0, "crash")
        edit_record(kc[0], lambda r: r.update(timed_out=True))
        reject("crash_relabelled_as_timeout_refused", lambda: run(kc, 1, "ok"))

        # CUDA preflight records every failure, including initialisation
        import cuda_preflight
        record_path = tmp / "preflight-fail.json"
        codes = []
        def broken(_model_dir):
            raise ImportError("transformers is broken")
        cuda_preflight.main([str(tmp / "model"), str(record_path)], run=broken, exit=codes.append)
        written = json.loads(record_path.read_text(encoding="utf-8"))
        check("preflight_initialisation_failure_recorded", codes == [3] and written["passes"] is False
              and "ImportError" in written["error"] and written["engineering_only"] is True)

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
