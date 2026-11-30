"""Mocked regressions for the capability-screen launcher and adjudicator. No real window or child."""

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
NAME = "capability-screen-v1-qwen15"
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


def attempts(scratch):
    return (scratch / NAME, scratch / f"{NAME}-attempt2")


def window_record(ready=True, low_sample=False):
    samples = [{"elapsed_seconds": 0.5 * i, "available_physical_bytes": 10 * GiB} for i in range(61)]
    if low_sample or not ready:
        samples[30]["available_physical_bytes"] = w.WINDOW_FLOOR - 1
    free = [s["available_physical_bytes"] for s in samples]
    return {"ready": ready and not low_sample, "complete_window": True, "threshold_bytes": w.WINDOW_FLOOR, "samples": samples,
            "minimum_free_bytes": min(free), "maximum_free_bytes": max(free), "started_utc": "2026-12-01T10:00:00+00:00"}


def run_case(scratch, *, ready=True, spot=10 * GiB, age=1.0, frozen=True, dirty=False, change_source=False,
             change_commit=False, invocations=1, target=0, exit_code=0, source_tag="same"):
    outputs = attempts(scratch)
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
        return {"x": "changed" if change_source and calls["sources"] > 1 else source_tag}

    def launch(command, output, timeout, before_spawn):
        log = output.with_suffix(".log")
        log.write_text("console", encoding="utf-8")
        pre = before_spawn()
        output.mkdir()
        record = {"command": command, "pid": 4321, "started_utc": "x", "ended_utc": "y", "elapsed_seconds": 10.0,
                  "timeout_seconds": timeout, "timed_out": False, "exit_code": exit_code, "child_reaped": True,
                  "console_sha256": sha_text(log), "captured_manifest_sha256": None,
                  "launcher_sha256": sha_text(ROOT / "pilot/reference/launch.py"), "pre_spawn": pre}
        output.with_name(output.name + "-exit.json").write_text(json.dumps(record), encoding="utf-8")
        return record

    with patch.object(w, "ATTEMPTS", outputs), patch.object(w, "frozen", lambda p: frozen), \
            patch.object(w, "git", git), patch.object(w, "spot", lambda: spot), patch.object(w, "sources", sources), \
            patch.object(w.check_headroom, "check", headroom), patch.object(w, "launch", launch), \
            patch.object(w.time, "monotonic", lambda: clock[0]):
        for _ in range(invocations):
            codes.append(w.main(outputs[target]))
    return outputs[target], codes


def receipts(output):
    return [json.loads(p.read_bytes()) for p in sorted(output.parent.glob(output.name + "-window*-receipt.json"))]


def launcher_controls():
    with tempfile.TemporaryDirectory() as d:
        out, codes = run_case(Path(d))
        r = receipts(out)
        check("ready_launches_once", codes == [0] and len(r) == 1 and r[0]["model_launched"] is True and r[0]["attempt"] == 1)
        reject("refuse_after_launch", lambda: run_case(Path(d)))
        reject("attempt2_refused_after_complete_attempt1", lambda: run_case(Path(d), target=1))
    with tempfile.TemporaryDirectory() as d:
        seq = iter([False, True])
        out, codes = run_case(Path(d), ready=lambda: next(seq), invocations=2)
        r = receipts(out)
        check("withheld_window_then_second_launches", codes == [78, 0] and [x["model_launched"] for x in r] == [False, True]
              and [x["window_index"] for x in r] == [1, 2])
    with tempfile.TemporaryDirectory() as d:
        out, codes = run_case(Path(d), ready=False, invocations=3)
        check("three_withheld_windows", codes == [78, 78, 78] and len(receipts(out)) == 3 and not out.exists())
        reject("windows_exhausted", lambda: run_case(Path(d)))
        reject("attempt2_refused_without_launched_attempt1", lambda: run_case(Path(d), target=1))
    with tempfile.TemporaryDirectory() as d:
        out, codes = run_case(Path(d), spot=9 * GiB - 1)
        check("spot_low_writes_nothing", codes == [79] and not list(Path(d).iterdir()))
    with tempfile.TemporaryDirectory() as d:
        out, codes = run_case(Path(d), spot=9 * GiB)
        check("spot_exact_floor_proceeds", codes == [0])
    with tempfile.TemporaryDirectory() as d:
        out, codes = run_case(Path(d), age=20.0)
        r = receipts(out)
        check("stale_window_withheld", codes == [78] and r[0]["model_launched"] is False and not out.exists()
              and "too old" in r[0]["launch_withheld_reason"] and (Path(d) / f"{NAME}-window1-withheld.log").exists()
              and "withheld_log_sha256" in r[0] and not out.with_suffix(".log").exists())
    with tempfile.TemporaryDirectory() as d:
        out, codes = run_case(Path(d), change_commit=True)
        check("commit_change_at_spawn_withheld", codes == [78] and not out.exists())
    with tempfile.TemporaryDirectory() as d:
        reject("source_change_during_readiness", lambda: run_case(Path(d), change_source=True))
    with tempfile.TemporaryDirectory() as d:
        reject("unfrozen_refused", lambda: run_case(Path(d), frozen=False))
        check("unfrozen_wrote_nothing", not list(Path(d).iterdir()))
    with tempfile.TemporaryDirectory() as d:
        reject("dirty_tree_refused", lambda: run_case(Path(d), dirty=True))
    with tempfile.TemporaryDirectory() as d:
        with patch.object(w, "ATTEMPTS", attempts(Path(d))):
            reject("wrong_output_refused", lambda: w.main(Path(d) / "capability-screen-v1-other"))
    with tempfile.TemporaryDirectory() as d:
        run_case(Path(d), exit_code=75)
        out2, codes = run_case(Path(d), target=1)
        check("attempt2_after_resource_exit", codes == [0] and receipts(out2)[0]["attempt"] == 2 and out2.exists())
    with tempfile.TemporaryDirectory() as d:
        run_case(Path(d), exit_code=1)
        reject("attempt2_refused_after_crash", lambda: run_case(Path(d), target=1))
    with tempfile.TemporaryDirectory() as d:
        run_case(Path(d), exit_code=75)
        reject("attempt2_refused_when_sources_changed", lambda: run_case(Path(d), target=1, source_tag="edited"))
    with tempfile.TemporaryDirectory() as d:
        first, _ = run_case(Path(d), exit_code=75)
        first.with_suffix(".log").write_text("edited console", encoding="utf-8")
        reject("attempt2_refused_when_attempt1_console_changed", lambda: run_case(Path(d), target=1))
        check("attempt2_refusal_wrote_nothing", not list(Path(d).glob(f"{NAME}-attempt2*")))
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / "p.md"
        p.write_text("# Title\n\n1 December 2026. **Status: frozen before neural inference.** More.\n", encoding="utf-8")
        ok = w.frozen(p)
        p.write_text("# Title\n\n1 December 2026, revision 2. **Status: draft for independent review, not frozen.**\n", encoding="utf-8")
        check("frozen_status_line_exact", ok and not w.frozen(p))


def sha_text(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def write_window(output, n, *, launched, ready=True, withheld=None, attempt=1):
    window_path, receipt_path = w.window_paths(output, n)
    window_path.write_text(json.dumps(window_record(ready=ready)), encoding="utf-8")
    receipt = {"attempt": attempt, "window_index": n, "code_commit": "a" * 40, "sources_sha256": w.sources(),
               "spot_available_bytes": 10 * GiB, "spot_floor_bytes": w.SPOT_FLOOR, "window_path": str(window_path),
               "window_sha256": sha_text(window_path), "readiness_native_status": 0 if ready else 78,
               "model_launched": False}
    if withheld:
        receipt["launch_withheld_reason"] = withheld
        console = output.with_name(f"{output.name}-window{n}-withheld.log")
        console.write_text("withheld console", encoding="utf-8")
        receipt["withheld_log_sha256"] = sha_text(console)
    receipt_path.write_text(json.dumps(receipt), encoding="utf-8")
    return receipt


def write_launch(output, n, *, exit_code=0, timed_out=False, attempt=1, manifest=True):
    receipt = write_window(output, n, launched=True, attempt=attempt)
    output.mkdir()
    digest = None
    if manifest:
        (output / "manifest.json").write_text(json.dumps({"git_commit": "a" * 40}), encoding="utf-8")
        (output / "summary.json").write_text(json.dumps({"elapsed_scoring_seconds": 1400.0}), encoding="utf-8")
        digest = sha_text(output / "manifest.json")
    log = output.with_suffix(".log")
    log.write_text("console", encoding="utf-8")
    command = [sys.executable, str(w.CHILD), "--model-dir", "D:/ic-data/qwen-1.5b-instruct", "--output", str(output)]
    pre = {"window_sha256": receipt["window_sha256"], "launch_delay_upper_bound_seconds": 1.5, "checked_utc": "2026-12-01T10:01:00+00:00"}
    terminal = {"command": command, "pid": 1234, "started_utc": "x", "ended_utc": "y", "elapsed_seconds": 1500.0,
                "timeout_seconds": w.TIMEOUT, "timed_out": timed_out, "exit_code": exit_code, "child_reaped": True,
                "console_sha256": sha_text(log), "captured_manifest_sha256": digest,
                "launcher_sha256": sha_text(ROOT / "pilot/reference/launch.py"), "pre_spawn": pre}
    output.with_name(output.name + "-exit.json").write_text(json.dumps(terminal), encoding="utf-8")
    receipt.update(model_launched=True, command=command, terminal=terminal,
                   launch_delay_upper_bound_seconds=1.5, pre_spawn_checked_utc=pre["checked_utc"])
    w.window_paths(output, n)[1].write_text(json.dumps(receipt), encoding="utf-8")
    return digest


def adjudicator_controls():
    fake_audit = lambda output, digest, allow_fixture=False: {"status": "completed"}

    def run(build, mutate=None, target=0):
        with tempfile.TemporaryDirectory() as d:
            outs = attempts(Path(d))
            digest = build(outs)
            if mutate:
                mutate(outs)
            with patch.object(w, "ATTEMPTS", outs):
                return adj.adjudicate(outs[target], digest, audit=fake_audit)

    simple = lambda outs: write_launch(outs[0], 1)
    check("adjudicate_valid", run(simple)["external"]["windows_used"] == 1)

    def with_withheld(outs):
        write_window(outs[0], 1, launched=False, ready=False)
        write_window(outs[0], 2, launched=False, ready=True, withheld="last readiness sample too old")
        return write_launch(outs[0], 3)
    check("adjudicate_accepts_validly_withheld_windows", run(with_withheld)["external"]["windows_used"] == 3)

    def edit_receipt(n, change, output_index=0):
        def mutate(outs):
            path = w.window_paths(outs[output_index], n)[1]
            value = json.loads(path.read_bytes())
            change(value)
            path.write_text(json.dumps(value), encoding="utf-8")
        return mutate

    def edit_terminal(change):
        def mutate(outs):
            path = outs[0].with_name(outs[0].name + "-exit.json")
            value = json.loads(path.read_bytes()); change(value)
            path.write_text(json.dumps(value), encoding="utf-8")
            rp = w.window_paths(outs[0], 1)[1]
            receipt = json.loads(rp.read_bytes()); change(receipt["terminal"])
            rp.write_text(json.dumps(receipt), encoding="utf-8")
        return mutate
    cases = {
        "exit_nonzero": (simple, edit_terminal(lambda t: t.__setitem__("exit_code", 75))),
        "timed_out": (simple, edit_terminal(lambda t: t.__setitem__("timed_out", True))),
        "stale_pre_spawn": (simple, edit_terminal(lambda t: t["pre_spawn"].__setitem__("launch_delay_upper_bound_seconds", 20.0))),
        "wrong_command": (simple, edit_terminal(lambda t: t.__setitem__("command", ["python", "other.py"]))),
        "manifest_digest_mismatch": (simple, edit_terminal(lambda t: t.__setitem__("captured_manifest_sha256", "0" * 64))),
        "commit_mismatch": (simple, edit_receipt(1, lambda r: r.__setitem__("code_commit", "b" * 40))),
        "spot_below_floor": (simple, edit_receipt(1, lambda r: r.__setitem__("spot_available_bytes", 8 * GiB))),
        "not_launched": (simple, edit_receipt(1, lambda r: r.__setitem__("model_launched", False))),
        "sources_changed": (simple, edit_receipt(1, lambda r: r["sources_sha256"].__setitem__("x", "y"))),
        "withheld_window_bad_sources": (with_withheld, edit_receipt(2, lambda r: r["sources_sha256"].__setitem__("x", "y"))),
        "withheld_window_bad_reason": (with_withheld, edit_receipt(2, lambda r: r.__setitem__("launch_withheld_reason", "other"))),
        "not_ready_window_claims_ready": (with_withheld, edit_receipt(1, lambda r: r.__setitem__("readiness_native_status", 0))),
        "earlier_window_launched": (with_withheld, edit_receipt(1, lambda r: r.__setitem__("model_launched", True))),
        "orphan_window_record": (simple, lambda outs: w.window_paths(outs[0], 3)[0].write_text("{}", encoding="utf-8")),
        "extra_inventory": (simple, lambda outs: (outs[0].parent / f"{NAME}-copy").mkdir()),
        "console_changed": (simple, lambda outs: outs[0].with_suffix(".log").write_text("edited", encoding="utf-8")),
        "withheld_console_deleted_with_digest": (with_withheld, lambda outs: (
            outs[0].with_name(f"{NAME}-window2-withheld.log").unlink(),
            edit_receipt(2, lambda r: r.pop("withheld_log_sha256"))(outs))),
        "withheld_console_edited": (with_withheld, lambda outs: outs[0].with_name(f"{NAME}-window2-withheld.log").write_text("x", encoding="utf-8")),
    }
    for name, (build, mutate) in cases.items():
        reject(f"adjudicate_rejects_{name}", lambda b=build, m=mutate: run(b, m))

    def low_window(outs):
        window_path = w.window_paths(outs[0], 1)[0]
        window_path.write_text(json.dumps(window_record(low_sample=True)), encoding="utf-8")
        edit_receipt(1, lambda r: r.__setitem__("window_sha256", sha_text(window_path)))(outs)
    reject("adjudicate_rejects_low_sample", lambda: run(simple, low_window))

    def two_attempts(exit_code, timed_out=False):
        def build(outs):
            write_launch(outs[0], 1, exit_code=exit_code, timed_out=timed_out, manifest=False)
            return write_launch(outs[1], 1, attempt=2)
        return build
    check("adjudicate_attempt2_after_resource_exit", run(two_attempts(75), target=1)["external"]["prior_attempt"]["exit_code"] == 75)
    check("adjudicate_attempt2_after_timeout", run(two_attempts(-9, True), target=1)["external"]["attempt"] == 2)
    reject("adjudicate_rejects_attempt2_after_crash", lambda: run(two_attempts(1), target=1))

    def captured_prior(outs):
        write_launch(outs[0], 1, exit_code=75)
        return write_launch(outs[1], 1, attempt=2)
    check("adjudicate_attempt2_binds_prior_partial_output",
          "manifest.json" in run(captured_prior, target=1)["external"]["prior_attempt"]["partial_output_files_sha256"])
    import shutil
    reject("adjudicate_rejects_deleted_prior_output", lambda: run(captured_prior, lambda outs: shutil.rmtree(outs[0]), target=1))
    reject("adjudicate_rejects_changed_prior_manifest",
           lambda: run(captured_prior, lambda outs: (outs[0] / "manifest.json").write_text("{}", encoding="utf-8"), target=1))
    reject("adjudicate_rejects_other_output", lambda: adj.adjudicate(Path("D:/ic-data/elsewhere"), "0" * 64, audit=fake_audit))


def main():
    launcher_controls()
    adjudicator_controls()
    print(json.dumps({"passed": len(PASSED), "checks": PASSED}, indent=1))


if __name__ == "__main__":
    main()
