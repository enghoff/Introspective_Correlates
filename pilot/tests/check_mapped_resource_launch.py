"""Mocked regressions for the additional-window mapped wrapper: original eight cases plus spot precondition."""

import contextlib
import importlib.util
import io
import json
from pathlib import Path
import tempfile
from types import SimpleNamespace
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("mapped_cpu_resource_launch", ROOT / "pilot/reference/launch_mapped_cpu_v1_resource.py")
w = importlib.util.module_from_spec(spec)
spec.loader.exec_module(w)

GiB = 1024 ** 3
CASES = ("ready", "slow_receipt", "slow_log_open", "stale", "not_ready", "source_changed",
         "source_changed_at_spawn", "commit_changed_at_spawn", "spot_low", "spot_exact_floor")


def main():
    passed = []
    for case in CASES:
        with tempfile.TemporaryDirectory(prefix="mapped-resource-launch-") as scratch:
            output = Path(scratch) / "unused"
            clock = [0.0]
            state = {"sources_calls": 0, "spawned": 0, "head_calls": 0, "windows": 0}
            original_save = w.save
            original_open = Path.open

            def ready(path):
                state["windows"] += 1
                original_save(path, {"ready": case != "not_ready", "threshold_bytes": 6 * GiB,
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

            spot_value = {"spot_low": 7 * GiB - 1, "spot_exact_floor": 7 * GiB}.get(case, 8 * GiB)
            frozen = SimpleNamespace(read_text=lambda **kw: "Status: frozen before installed-model inference.")
            with patch.object(w, "PROTOCOL", frozen), patch.object(w, "BASE_PROTOCOL", frozen), \
                 patch.object(w.subprocess, "check_output", git), patch.object(w, "spot", lambda: spot_value), \
                 patch.object(w, "sources", sources), patch.object(w.check_headroom, "check", ready), \
                 patch.object(w.time, "monotonic", lambda: clock[0]), patch.object(w, "save", save), \
                 patch.object(Path, "open", open_path), patch.object(w.subprocess, "Popen", popen), \
                 contextlib.redirect_stdout(io.StringIO()):
                if case == "source_changed":
                    try:
                        w.main(output)
                    except ValueError as error:
                        assert "source changed" in str(error)
                    else:
                        raise AssertionError("source change accepted")
                else:
                    code = w.main(output)
                    assert code == {"ready": 0, "spot_exact_floor": 0, "spot_low": 79}.get(case, 78), (case, code)
            spots = [json.loads(line) for line in output.with_name(output.name + "-spots.jsonl").read_text(encoding="utf-8").splitlines()]
            assert len(spots) == 1 and spots[0]["available_physical_bytes"] == spot_value
            assert spots[0]["passed"] is (case != "spot_low")
            receipt_path = output.with_name(output.name + "-readiness-launch.json")
            if case == "spot_low":
                assert state["windows"] == 0 and state["spawned"] == 0
                assert not receipt_path.exists() and not output.with_name(output.name + "-headroom.json").exists()
                passed.append(case)
                continue
            assert state["windows"] == 1
            receipt = json.loads(receipt_path.read_bytes())
            assert receipt["spot"] == spots[0]
            launched = case in ("ready", "spot_exact_floor")
            assert state["spawned"] == (1 if launched else 0)
            assert receipt["model_launched"] is launched
            if launched:
                assert receipt["terminal"]["pre_spawn"]["launch_delay_upper_bound_seconds"] == state["actual_age"] == 0
                assert receipt["terminal"]["pre_spawn"]["window_sha256"] == receipt["window_sha256"]
            elif case in ("slow_receipt", "slow_log_open", "stale"):
                assert receipt["launch_delay_upper_bound_seconds"] >= 20
                assert "launch_withheld_reason" in receipt
            passed.append(case)
    real = w.sources()
    original = w.base.sources()
    assert all(real[k] == v for k, v in original.items())
    assert set(real) - set(original) == {"pilot/reference/launch_mapped_cpu_v1_resource.py",
                                         "docs/mapped-cpu-resource-disposition-v1.md",
                                         "pilot/reference/adjudicate_mapped_cpu_v1_resource.py"}
    passed.append("binds_all_original_sources_plus_supplement")
    print(json.dumps({"scope": "mock clocks/spot/readiness/child; no resource window or model", "checks": len(passed), "passed": passed}, indent=2))


if __name__ == "__main__":
    main()
