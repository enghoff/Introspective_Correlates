"""Mocked regressions for the capability-screen launcher and adjudicator. No real window or child."""

from copy import deepcopy
import hashlib
import json
from pathlib import Path
import sys
import tempfile
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "pilot/reference"), str(ROOT / "pilot/screen")]
import adjudicate_screen_v1 as adj
import launch_screen_v1 as w

GiB = 1024 ** 3
PASSED = []


def check(name, condition):
    if not condition:
        raise AssertionError(name)
    PASSED.append(name)


def reject(name, operation):
    try:
        operation()
    except (ValueError, KeyError, TypeError) as error:
        PASSED.append(name)
        return error
    raise AssertionError(name + " accepted")


def window_record(ready=True, floor=w.WINDOW_FLOOR, low_sample=False):
    samples = [{"elapsed_seconds": 0.5 * i, "available_physical_bytes": 10 * GiB} for i in range(61)]
    if low_sample:
        samples[30]["available_physical_bytes"] = floor - 1
    free = [s["available_physical_bytes"] for s in samples]
    return {"ready": ready, "complete_window": True, "threshold_bytes": floor, "samples": samples,
            "minimum_free_bytes": min(free), "maximum_free_bytes": max(free), "started_utc": "2026-12-01T10:00:00+00:00"}


def run_case(scratch, *, ready=True, spot=10 * GiB, age=1.0, frozen=True, dirty=False, change_source=False,
             change_commit=False, invocations=1, output_name="capability-screen-v1-qwen15"):
    attempt = scratch / "capability-screen-v1-qwen15"
    clock = [0.0]
    calls = {"git_head": 0, "sources": 0}
    codes = []

    def headroom(path):
        record = window_record(ready=ready if not callable(ready) else ready())
        path.write_text(json.dumps(record), encoding="utf-8")
        clock[0] += 30.0 + age
        return 0 if record["ready"] else 78

    def git(*args):
        if args[0] == "status":
            return " M file" if dirty else ""
        calls["git_head"] += 1
        return ("b" if change_commit and calls["git_head"] > 1 else "a") * 40

    def sources():
        calls["sources"] += 1
        return {"x": "changed" if change_source and calls["sources"] > 1 else "same"}

    def launch(command, output, timeout, before_spawn):
        log = output.with_suffix(".log")
        log.write_text("console", encoding="utf-8")
        pre = before_spawn()
        output.mkdir()
        record = {"command": command, "exit_code": 0, "timed_out": False, "pre_spawn": pre, "timeout_seconds": timeout}
        output.with_name(output.name + "-exit.json").write_text(json.dumps(record), encoding="utf-8")
        return record

    with patch.object(w, "ATTEMPT", attempt), patch.object(w, "frozen", lambda p: frozen), \
            patch.object(w, "git", git), patch.object(w, "spot", lambda: spot), patch.object(w, "sources", sources), \
            patch.object(w.check_headroom, "check", headroom), patch.object(w, "launch", launch), \
            patch.object(w.time, "monotonic", lambda: clock[0]):
        for _ in range(invocations):
            codes.append(w.main(scratch / output_name))
    return attempt, codes


def receipts(attempt):
    return [json.loads(p.read_bytes()) for p in sorted(attempt.parent.glob(attempt.name + "-window*-receipt.json"))]


def launcher_controls():
    with tempfile.TemporaryDirectory() as d:
        attempt, codes = run_case(Path(d))
        r = receipts(attempt)
        check("ready_launches_once", codes == [0] and len(r) == 1 and r[0]["model_launched"] is True and attempt.is_dir())
        reject("refuse_after_launch", lambda: run_case(Path(d)))
    with tempfile.TemporaryDirectory() as d:
        seq = iter([False, True])
        attempt, codes = run_case(Path(d), ready=lambda: next(seq), invocations=2)
        r = receipts(attempt)
        check("withheld_window_then_second_launches", codes == [78, 0] and [x["model_launched"] for x in r] == [False, True]
              and [x["window_index"] for x in r] == [1, 2])
    with tempfile.TemporaryDirectory() as d:
        attempt, codes = run_case(Path(d), ready=False, invocations=3)
        check("three_withheld_windows", codes == [78, 78, 78] and len(receipts(attempt)) == 3 and not attempt.exists())
        reject("windows_exhausted", lambda: run_case(Path(d)))
    with tempfile.TemporaryDirectory() as d:
        attempt, codes = run_case(Path(d), spot=9 * GiB - 1)
        check("spot_low_writes_nothing", codes == [79] and not list(Path(d).iterdir()))
    with tempfile.TemporaryDirectory() as d:
        attempt, codes = run_case(Path(d), spot=9 * GiB)
        check("spot_exact_floor_proceeds", codes == [0])
    with tempfile.TemporaryDirectory() as d:
        attempt, codes = run_case(Path(d), age=20.0)
        r = receipts(attempt)
        check("stale_window_withheld", codes == [78] and r[0]["model_launched"] is False and not attempt.exists()
              and "too old" in r[0]["launch_withheld_reason"] and (Path(d) / f"{attempt.name}-window1-withheld.log").exists()
              and not attempt.with_suffix(".log").exists())
    with tempfile.TemporaryDirectory() as d:
        attempt, codes = run_case(Path(d), change_commit=True)
        check("commit_change_at_spawn_withheld", codes == [78] and not attempt.exists())
    with tempfile.TemporaryDirectory() as d:
        reject("source_change_during_readiness", lambda: run_case(Path(d), change_source=True))
        check("source_change_left_unlaunched_receipt", receipts(Path(d) / "capability-screen-v1-qwen15")[0]["model_launched"] is False)
    with tempfile.TemporaryDirectory() as d:
        reject("unfrozen_refused", lambda: run_case(Path(d), frozen=False))
        check("unfrozen_wrote_nothing", not list(Path(d).iterdir()))
    with tempfile.TemporaryDirectory() as d:
        reject("dirty_tree_refused", lambda: run_case(Path(d), dirty=True))
    with tempfile.TemporaryDirectory() as d:
        reject("wrong_output_refused", lambda: run_case(Path(d), output_name="capability-screen-v1-other"))
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / "p.md"
        p.write_text("# Title\n\n1 December 2026. **Status: frozen before neural inference.** More.\n", encoding="utf-8")
        ok = w.frozen(p)
        p.write_text("# Title\n\n1 December 2026. **Status: draft for independent review, not frozen.**\n", encoding="utf-8")
        check("frozen_status_line_exact", ok and not w.frozen(p))


def sha_text(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def build_valid(scratch):
    attempt = scratch / "capability-screen-v1-qwen15"
    attempt.mkdir()
    (attempt / "manifest.json").write_text(json.dumps({"git_commit": "a" * 40}), encoding="utf-8")
    digest = sha_text(attempt / "manifest.json")
    log = attempt.with_suffix(".log")
    log.write_text("console", encoding="utf-8")
    window_path, receipt_path = w.window_paths(attempt, 1)
    window_path.write_text(json.dumps(window_record()), encoding="utf-8")
    command = [sys.executable, str(w.CHILD), "--model-dir", "D:/ic-data/qwen-1.5b-instruct", "--output", str(attempt)]
    pre = {"window_sha256": sha_text(window_path), "launch_delay_upper_bound_seconds": 1.5, "checked_utc": "2026-12-01T10:01:00+00:00"}
    terminal = {"command": command, "pid": 1234, "started_utc": "x", "ended_utc": "y", "elapsed_seconds": 1500.0,
                "timeout_seconds": w.TIMEOUT, "timed_out": False, "exit_code": 0, "child_reaped": True,
                "console_sha256": sha_text(log), "captured_manifest_sha256": digest,
                "launcher_sha256": sha_text(ROOT / "pilot/reference/launch.py"), "pre_spawn": pre}
    attempt.with_name(attempt.name + "-exit.json").write_text(json.dumps(terminal), encoding="utf-8")
    receipt = {"window_index": 1, "code_commit": "a" * 40, "sources_sha256": w.sources(), "spot_available_bytes": 10 * GiB,
               "window_path": str(window_path), "window_sha256": sha_text(window_path), "readiness_native_status": 0,
               "model_launched": True, "command": command, "terminal": terminal,
               "launch_delay_upper_bound_seconds": 1.5, "pre_spawn_checked_utc": pre["checked_utc"]}
    receipt_path.write_text(json.dumps(receipt), encoding="utf-8")
    return attempt, digest


def adjudicator_controls():
    fake_audit = lambda output, digest, allow_fixture=False: {"status": "completed"}

    def run(mutate=None):
        with tempfile.TemporaryDirectory() as d:
            attempt, digest = build_valid(Path(d))
            if mutate:
                digest = mutate(attempt, digest) or digest
            with patch.object(w, "ATTEMPT", attempt):
                return adj.adjudicate(attempt, digest, audit=fake_audit)
    result = run()
    check("adjudicate_valid", result["external"]["windows_used"] == 1 and result["external"]["exit_code"] == 0)

    def edit(name, change):
        def mutate(attempt, digest):
            path = attempt.with_name(attempt.name + name)
            value = json.loads(path.read_bytes())
            change(value)
            path.write_text(json.dumps(value), encoding="utf-8")
        return mutate

    def both(change):
        def mutate(attempt, digest):
            for name in ("-exit.json",):
                edit(name, change)(attempt, digest)
            r = attempt.with_name(attempt.name + "-window1-receipt.json")
            value = json.loads(r.read_bytes())
            change(value["terminal"])
            r.write_text(json.dumps(value), encoding="utf-8")
        return mutate
    cases = {
        "exit_nonzero": both(lambda t: t.__setitem__("exit_code", 75)),
        "timed_out": both(lambda t: t.__setitem__("timed_out", True)),
        "stale_pre_spawn": both(lambda t: t["pre_spawn"].__setitem__("launch_delay_upper_bound_seconds", 20.0)),
        "wrong_command": both(lambda t: t.__setitem__("command", ["python", "other.py"])),
        "manifest_digest_mismatch": both(lambda t: t.__setitem__("captured_manifest_sha256", "0" * 64)),
        "receipt_terminal_mismatch": edit("-exit.json", lambda t: t.__setitem__("pid", 999)),
        "commit_mismatch": edit("-window1-receipt.json", lambda r: r.__setitem__("code_commit", "b" * 40)),
        "spot_below_floor": edit("-window1-receipt.json", lambda r: r.__setitem__("spot_available_bytes", 8 * GiB)),
        "not_launched": edit("-window1-receipt.json", lambda r: r.__setitem__("model_launched", False)),
        "sources_changed": edit("-window1-receipt.json", lambda r: r["sources_sha256"].__setitem__("x", "y")),
    }
    for name, mutate in cases.items():
        reject(f"adjudicate_rejects_{name}", lambda m=mutate: run(m))

    def console_changed(attempt, digest):
        attempt.with_suffix(".log").write_text("edited", encoding="utf-8")
    reject("adjudicate_rejects_console_changed", lambda: run(console_changed))

    def low_window(attempt, digest):
        window_path = w.window_paths(attempt, 1)[0]
        window_path.write_text(json.dumps(window_record(low_sample=True)), encoding="utf-8")
        for name in ("-window1-receipt.json",):
            edit(name, lambda r: r.__setitem__("window_sha256", sha_text(window_path)))(attempt, digest)
    reject("adjudicate_rejects_low_sample", lambda: run(low_window))

    def earlier_launched(attempt, digest):
        old_w, old_r = w.window_paths(attempt, 1)
        new_w, new_r = w.window_paths(attempt, 2)
        old_w.rename(new_w)
        receipt = json.loads(old_r.read_bytes())
        receipt.update(window_index=2, window_path=str(new_w))
        new_r.write_text(json.dumps(receipt), encoding="utf-8")
        old_r.write_text(json.dumps({"window_index": 1, "model_launched": True}), encoding="utf-8")
    reject("adjudicate_rejects_earlier_window_launched", lambda: run(earlier_launched))

    def earlier_withheld(attempt, digest):
        old_w, old_r = w.window_paths(attempt, 1)
        new_w, new_r = w.window_paths(attempt, 2)
        old_w.rename(new_w)
        receipt = json.loads(old_r.read_bytes())
        receipt.update(window_index=2, window_path=str(new_w))
        new_r.write_text(json.dumps(receipt), encoding="utf-8")
        old_r.write_text(json.dumps({"window_index": 1, "model_launched": False}), encoding="utf-8")
        old_w.write_text(json.dumps(window_record(ready=False)), encoding="utf-8")
    with tempfile.TemporaryDirectory() as d:
        attempt, digest = build_valid(Path(d))
        earlier_withheld(attempt, digest)
        with patch.object(w, "ATTEMPT", attempt):
            check("adjudicate_accepts_earlier_withheld_window", adj.adjudicate(attempt, digest, audit=fake_audit)["external"]["windows_used"] == 2)

    def extra_file(attempt, digest):
        (attempt.parent / "capability-screen-v1-qwen15-copy").mkdir()
    reject("adjudicate_rejects_extra_inventory", lambda: run(extra_file))
    reject("adjudicate_rejects_other_output", lambda: adj.adjudicate(Path("D:/ic-data/elsewhere"), "0" * 64, audit=fake_audit))


def main():
    launcher_controls()
    adjudicator_controls()
    print(json.dumps({"passed": len(PASSED), "checks": PASSED}, indent=1))


if __name__ == "__main__":
    main()
