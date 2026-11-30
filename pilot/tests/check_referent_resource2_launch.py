"""Mocked regressions for the owner-directed additional referent/payload wrapper (port of the mapped checks).

Original eight launch cases plus the spot precondition, named-output, single-window,
spot-log cap/spacing/deadline, exact freeze-line and deliberately broken-gate controls.
No real readiness window, spot reading or child process is used.
"""

import contextlib
from datetime import datetime, timedelta, timezone
import importlib.util
import io
import json
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "pilot/reference"))
spec = importlib.util.spec_from_file_location("referent_resource2_launch", ROOT / "pilot/reference/launch_referent_v1_resource2.py")
w = importlib.util.module_from_spec(spec)
spec.loader.exec_module(w)

GiB = 1024 ** 3
NAME = "referent-payload-v1-qwen15-resource2"
CASES = ("ready", "slow_receipt", "slow_log_open", "stale", "not_ready", "source_changed",
         "source_changed_at_spawn", "commit_changed_at_spawn", "spot_low", "spot_exact_floor",
         "interrupted_then_reinvoke", "wrong_output_name", "other_window_exists", "spots_exhausted",
         "spot_too_soon", "earlier_failed_spot_then_pass", "deadline_passed", "broken_gate_spot_floor_zero",
         "rerun_after_log_deleted", "rerun_after_reservation_deleted")


def failed_line(index, minutes_ago):
    return {"index": index, "measured_utc": (datetime.now(timezone.utc) - timedelta(minutes=minutes_ago)).isoformat(),
            "available_physical_bytes": 8 * GiB, "spot_floor_bytes": 9 * GiB, "passed": False, "code_commit": "a" * 40}


def run_case(case, scratch):
    output = scratch / NAME
    clock = [0.0]
    state = {"sources_calls": 0, "spawned": 0, "head_calls": 0, "windows": 0}
    original_save = w.save
    original_open = Path.open
    spots_path = scratch / (NAME + "-spots.jsonl")
    prior = {"spots_exhausted": [failed_line(i, 60 - 6 * i) for i in range(8)],
             "spot_too_soon": [failed_line(0, 1)],
             "earlier_failed_spot_then_pass": [failed_line(0, 10)]}.get(case, [])
    if prior:
        spots_path.write_text("".join(json.dumps(r) + "\n" for r in prior), encoding="utf-8")
    if case == "other_window_exists":
        (scratch / "referent-payload-v1-qwen15-resource3-headroom.json").write_text("{}", encoding="utf-8")
    interrupted = [case in ("interrupted_then_reinvoke", "rerun_after_log_deleted", "rerun_after_reservation_deleted")]

    def ready(path):
        state["windows"] += 1
        if interrupted[0]:
            interrupted[0] = False
            raise KeyboardInterrupt
        original_save(path, {"ready": case != "not_ready", "threshold_bytes": w.WINDOW_FLOOR,
                             "complete_window": True, "minimum_free_bytes": 10 * GiB,
                             "samples": [{"elapsed_seconds": 0.0}] * 61}, initial=True)
        if case == "stale":
            clock[0] += 20
        return 78 if case == "not_ready" else 0

    def save(path, value, **kwargs):
        original_save(path, value, **kwargs)
        if case == "slow_receipt" and "launch_requested_utc" in value:
            clock[0] += 20

    def sources():
        state["sources_calls"] += 1
        return {"fixed": "changed" if (case == "source_changed" and state["sources_calls"] > 1 or case == "source_changed_at_spawn" and state["sources_calls"] > 2) else "same"}

    def git(command, **kwargs):
        if "status" in command:
            return ""
        state["head_calls"] += 1
        return ("b" if case == "commit_changed_at_spawn" and state["head_calls"] > 1 else "a") * 40

    def open_path(path, *args, **kwargs):
        result = original_open(path, *args, **kwargs)
        if case == "slow_log_open" and path.suffix == ".log":
            clock[0] += 20
        return result

    def popen(*args, **kwargs):
        state["spawned"] += 1
        state["actual_age"] = clock[0]
        return SimpleNamespace(pid=123, wait=lambda **kw: 0, poll=lambda: 0)

    spot_value = {"spot_low": 9 * GiB - 1, "spot_exact_floor": 9 * GiB, "broken_gate_spot_floor_zero": 9 * GiB - 1}.get(case, 10 * GiB)
    deadline = datetime.now(timezone.utc) - timedelta(seconds=1) if case == "deadline_passed" else w.DEADLINE_UTC
    floor = 0 if case == "broken_gate_spot_floor_zero" else w.SPOT_FLOOR
    target = scratch / "referent-payload-v1-qwen15-resource3" if case == "wrong_output_name" else output
    codes = []
    with patch.object(w, "ATTEMPT", output), patch.object(w, "frozen", lambda path: True), \
         patch.object(w, "DEADLINE_UTC", deadline), patch.object(w, "SPOT_FLOOR", floor), \
         patch.object(w.subprocess, "check_output", git), patch.object(w, "spot", lambda: spot_value), \
         patch.object(w, "sources", sources), patch.object(w.check_headroom, "check", ready), \
         patch.object(w.time, "monotonic", lambda: clock[0]), patch.object(w, "save", save), \
         patch.object(Path, "open", open_path), patch.object(w.subprocess, "Popen", popen), \
         contextlib.redirect_stdout(io.StringIO()):
        for attempt in range(2 if interrupted[0] else 1):
            if attempt == 1 and case == "rerun_after_log_deleted":
                spots_path.unlink()
            if attempt == 1 and case == "rerun_after_reservation_deleted":
                (scratch / (NAME + "-reservation.json")).unlink()
            try:
                codes.append(w.main(target))
            except KeyboardInterrupt:
                codes.append("KeyboardInterrupt")
            except ValueError as error:
                codes.append(f"ValueError:{error}")
    return output, spots_path, state, spot_value, codes


def main():
    passed = []
    for case in CASES:
        with tempfile.TemporaryDirectory(prefix="mapped-resource-launch-") as scratch:
            output, spots_path, state, spot_value, codes = run_case(case, Path(scratch))
            receipt_path = output.with_name(output.name + "-readiness-launch.json")
            spots = [json.loads(line) for line in spots_path.read_text(encoding="utf-8").splitlines()] if spots_path.exists() else []
            refused = {"source_changed": "source changed", "interrupted_then_reinvoke": "preserve existing",
                       "rerun_after_log_deleted": "preserve existing", "rerun_after_reservation_deleted": "consumed the single window",
                       "wrong_output_name": "named resource2", "other_window_exists": "another referent/payload readiness window",
                       "spots_exhausted": "exhausted", "spot_too_soon": "five minutes", "deadline_passed": "deadline"}
            if case in ("interrupted_then_reinvoke", "rerun_after_log_deleted", "rerun_after_reservation_deleted"):
                # A passing spot writes two records (log line and exclusive reservation);
                # deleting either one alone still refuses a second window.
                assert codes[0] == "KeyboardInterrupt" and refused[case] in codes[1], (case, codes)
                assert state["windows"] == 1 and state["spawned"] == 0
                assert len(spots) == (0 if case == "rerun_after_log_deleted" else 1)
            elif case == "broken_gate_spot_floor_zero":
                # Deliberately broken control: removing the floor must let a low spot launch,
                # proving the ordinary spot_low case depends on the gate.
                assert codes == [0] and state["spawned"] == 1, codes
            elif case in refused:
                assert len(codes) == 1 and str(codes[0]).startswith("ValueError") and refused[case] in codes[0], (case, codes)
                assert state["spawned"] == 0
                if case == "source_changed":
                    # Detected after the window, as in the reviewed wrapper: window consumed, no launch.
                    assert state["windows"] == 1 and json.loads(receipt_path.read_bytes())["model_launched"] is False
                else:
                    assert state["windows"] == 0 and not receipt_path.exists()
                    assert len(spots) == {"spots_exhausted": 8, "spot_too_soon": 1}.get(case, 0), (case, len(spots))
            elif case == "spot_low":
                assert codes == [79] and state["windows"] == 0 and state["spawned"] == 0
                assert not receipt_path.exists() and len(spots) == 1 and spots[0]["passed"] is False
            else:
                expected = 0 if case in ("ready", "spot_exact_floor", "earlier_failed_spot_then_pass") else 78
                assert codes == [expected], (case, codes)
                assert state["windows"] == 1
                receipt = json.loads(receipt_path.read_bytes())
                assert receipt["spot"] == spots[-1] and spots[-1]["passed"] is True and spots[-1]["index"] == len(spots) - 1
                assert receipt["spots_sha256"] == w.sha(spots_path)
                reservation = json.loads((output.parent / (NAME + "-reservation.json")).read_bytes())
                assert reservation == {"spot": spots[-1], "spots_sha256": receipt["spots_sha256"]}
                if "command" in receipt:
                    assert receipt["command"][-1] == str(output.resolve())
                launched = expected == 0
                assert state["spawned"] == (1 if launched else 0)
                assert receipt["model_launched"] is launched
                if launched:
                    assert receipt["terminal"]["pre_spawn"]["launch_delay_upper_bound_seconds"] == state["actual_age"] == 0
                    assert receipt["terminal"]["pre_spawn"]["window_sha256"] == receipt["window_sha256"]
                elif case in ("slow_receipt", "slow_log_open", "stale"):
                    assert receipt["launch_delay_upper_bound_seconds"] >= 20
                    assert "launch_withheld_reason" in receipt
            passed.append(case)
    import launch_referent_v1_resource as resource1
    real = w.sources()
    previous = resource1.sources()
    assert all(real[k] == v for k, v in previous.items() if k != "pilot/reference/launch_referent_v1_resource.py")
    assert set(real) - set(previous) == {"pilot/reference/launch_referent_v1_resource2.py", "docs/referent-payload-resource-disposition-v2.md",
                                         "pilot/reference/adjudicate_referent_v1_resource2.py"}
    assert set(previous) - set(real) == {"pilot/reference/launch_referent_v1_resource.py"}
    passed.append("binds_resource1_sources_plus_supplement")
    assert w.frozen(ROOT / "docs/referent-payload-development-v1.md")
    passed.append("exact_status_line_base_protocol")
    with tempfile.TemporaryDirectory() as scratch:
        quoted = Path(scratch) / "quoted.md"
        quoted.write_text("# Title\n\n30 November 2026. **Status: draft.** Later we write " + w.STATUS + "\n", encoding="utf-8")
        exact = Path(scratch) / "exact.md"
        exact.write_text("# Title\n\n" + w.STATUS + " Rest.\n", encoding="utf-8")
        assert not w.frozen(quoted) and w.frozen(exact)
    passed.append("quoted_status_rejected_exact_status_accepted")
    # Constants the port changed are pinned to their independent sources.
    sys.path[:0] = [str(ROOT / "pilot/syntax"), str(ROOT / "pilot/referent"), str(ROOT / "pilot")]
    import check_headroom
    import referent_resources
    import run_referent_v1
    from datetime import datetime, timezone
    assert w.WINDOW_FLOOR == check_headroom.THRESHOLD == int(8.5 * GiB)
    assert w.TIMEOUT == referent_resources.MAX_SECONDS == run_referent_v1.PROFILE["runtime_cap_seconds"] == 1800
    assert w.CHILD.resolve() == (ROOT / "pilot/referent/run_referent_v1.py").resolve()
    assert w.DEADLINE_UTC == datetime(2026, 12, 1, 18, 30, tzinfo=timezone.utc)
    assert (w.SPOT_FLOOR, w.MAX_SPOTS, w.MIN_SPACING_SECONDS, w.MAX_DELAY) == (9 * GiB, 8, 300, 15)
    assert w.ATTEMPT == Path("D:/ic-data/referent-payload-v1-qwen15-resource2")
    assert w.PRIOR_WINDOWS == {"referent-payload-v1-qwen15-attempt1-headroom.json", "referent-payload-v1-qwen15-resource1-headroom.json"}
    passed.append("constants_pinned_to_helper_guard_child_profile")
    with tempfile.TemporaryDirectory(prefix="referent-resource2-command-") as scratch:
        output, spots_path, state, spot_value, codes = run_case("ready", Path(scratch))
        receipt = json.loads(output.with_name(output.name + "-readiness-launch.json").read_bytes())
        assert receipt["command"] == [sys.executable, str(w.CHILD), "--model-dir", "D:/ic-data/qwen-1.5b-instruct", "--output", str(output.resolve())]
        assert receipt["terminal"]["timeout_seconds"] == 1800
    passed.append("exact_child_command_and_timeout")
    with tempfile.TemporaryDirectory(prefix="referent-resource2-base-") as scratch, \
         patch.object(w, "ATTEMPT", Path(scratch) / NAME), patch.object(w, "frozen", lambda path: path != w.BASE_PROTOCOL), \
         patch.object(w.subprocess, "check_output", lambda *a, **k: ""):
        try:
            w.main(Path(scratch) / NAME)
        except ValueError as error:
            assert "unfrozen" in str(error)
        else:
            raise AssertionError("unfrozen base protocol accepted")
        assert not list(Path(scratch).iterdir())
    passed.append("unfrozen_base_protocol_refused")
    print(json.dumps({"scope": "mock clocks/spot/readiness/child; no resource window or model", "checks": len(passed), "passed": passed}, indent=2))


if __name__ == "__main__":
    main()
