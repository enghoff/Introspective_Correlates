"""Bounded referent launch regressions: clocks and child creation are mocked."""

import contextlib
import importlib.util
import io
import json
from pathlib import Path
import tempfile
from types import SimpleNamespace
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("referent_resource_launch", ROOT / "pilot/reference/launch_referent_v1_resource.py")
w = importlib.util.module_from_spec(spec)
spec.loader.exec_module(w)


def main():
    passed = []
    for case in ("ready", "slow_receipt", "slow_log_open", "stale", "not_ready", "source_changed", "source_changed_at_spawn", "commit_changed_at_spawn"):
        with tempfile.TemporaryDirectory(prefix="referent-launch-") as scratch:
            output = Path(scratch) / "unused"
            clock = [0.0]
            state = {"sources_calls": 0, "spawned": 0, "head_calls": 0}
            original_save = w.save
            original_open = Path.open

            def ready(path):
                original_save(path, {"ready": case != "not_ready", "threshold_bytes": int(8.5 * 1024 ** 3),
                                     "complete_window": True, "minimum_free_bytes": 10 * 1024 ** 3,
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

            with patch.object(w, "PROTOCOL", SimpleNamespace(read_text=lambda **kw: "Status: frozen before neural inference.")), \
                 patch.object(w.subprocess, "check_output", git), \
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
                    assert code == (0 if case == "ready" else 78)
            receipt = json.loads(output.with_name(output.name + "-readiness-launch.json").read_bytes())
            assert state["spawned"] == (1 if case == "ready" else 0)
            assert receipt["model_launched"] is (case == "ready")
            if case == "ready":
                assert receipt["terminal"]["pre_spawn"]["launch_delay_upper_bound_seconds"] == state["actual_age"] == 0
                assert receipt["terminal"]["pre_spawn"]["window_sha256"] == receipt["window_sha256"]
            elif case in ("slow_receipt", "slow_log_open", "stale"):
                assert receipt["launch_delay_upper_bound_seconds"] >= 20
                assert "launch_withheld_reason" in receipt
            passed.append(case)
    print(json.dumps({"scope": "mock clocks/readiness/child; no resource window or model", "checks": len(passed), "passed": passed}, indent=2))


if __name__ == "__main__":
    main()
