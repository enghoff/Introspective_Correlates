"""Synthetic receipts for the additional-window adjudicator: original twelve cases plus spot precondition."""

from copy import deepcopy
import json
from pathlib import Path
import sys
import tempfile
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "pilot/reference"))
import adjudicate_mapped_cpu_v1_resource as a

GiB = 1024 ** 3
CASES = ("valid", "guard_exit", "timed_out", "not_reaped", "wrong_manifest", "stale",
         "source_changed", "commit_changed", "short_window", "low_sample", "bad_spacing", "changed_log",
         "original_wrapper_sources", "spot_low", "spot_missing_from_log", "spot_altered", "earlier_failed_spot")


def main():
    passed = []
    for case in CASES:
        with tempfile.TemporaryDirectory(prefix="mapped-resource-adjudicate-") as scratch:
            output = Path(scratch) / "child"; output.mkdir(); digest = "b" * 64; commit = "a" * 40
            log = output.with_suffix(".log"); log.write_text("software fixture; no child ran\n", encoding="utf-8")
            window = {"evidence_kind": "software_fixture_no_real_readiness", "ready": True, "complete_window": True,
                      "threshold_bytes": 6 * GiB, "samples": [{"elapsed_seconds": i * .5, "available_physical_bytes": 7 * GiB} for i in range(61)],
                      "minimum_free_bytes": 7 * GiB, "maximum_free_bytes": 7 * GiB,
                      "sources_sha256": {p: a.child.sha(ROOT / p) for p in ("pilot/reference/check_mapped_headroom.py", "pilot/resources.py", "docs/mapped-cpu-preflight-v1.md")}}
            if case == "short_window": window["samples"].pop()
            if case == "low_sample": window["samples"][30]["available_physical_bytes"] = 6 * GiB - 1
            if case == "bad_spacing": window["samples"][30]["elapsed_seconds"] += .3
            wp = output.with_name(output.name + "-headroom.json"); wp.write_text(json.dumps(window), encoding="utf-8")
            command = [sys.executable, str(a.wrapper.CHILD), "--model-dir", "D:/ic-data/qwen-1.5b-instruct", "--output", str(output.resolve())]
            terminal = {"evidence_kind": "software_fixture_no_real_child", "command": command, "pid": 123,
                        "exit_code": 75 if case == "guard_exit" else 0, "timed_out": case == "timed_out", "child_reaped": case != "not_reaped",
                        "timeout_seconds": 120, "elapsed_seconds": 1., "captured_manifest_sha256": "c" * 64 if case == "wrong_manifest" else digest,
                        "launcher_sha256": a.child.sha(ROOT / "pilot/reference/launch.py"), "console_sha256": a.child.sha(log),
                        "pre_spawn": {"window_sha256": a.child.sha(wp), "launch_delay_upper_bound_seconds": 16. if case == "stale" else .1, "checked_utc": "2026-11-30T00:00:00+00:00"}}
            spot_free = 7 * GiB - 1 if case == "spot_low" else 8 * GiB
            spot = {"measured_utc": "2026-11-30T00:00:00+00:00", "available_physical_bytes": spot_free,
                    "spot_floor_bytes": 7 * GiB, "passed": spot_free >= 7 * GiB, "code_commit": commit}
            sp = output.with_name(output.name + "-spots.jsonl")
            logged = []
            if case == "earlier_failed_spot":
                logged.append({**spot, "available_physical_bytes": 6 * GiB, "passed": False})
            if case != "spot_missing_from_log":
                logged.append(spot)
            sp.write_text("".join(json.dumps(r) + "\n" for r in logged), encoding="utf-8")
            sources = a.wrapper.sources()
            if case == "original_wrapper_sources":
                import launch_mapped_cpu_v1 as original
                sources = original.sources()
            receipt = {"evidence_kind": "software_fixture_no_real_launch", "model_launched": True, "readiness_native_status": 0,
                       "code_commit": "c" * 40 if case == "commit_changed" else commit, "sources_sha256": sources,
                       "spot": dict(spot, available_physical_bytes=9 * GiB) if case == "spot_altered" else spot,
                       "spots_path": str(sp.resolve()),
                       "window_path": str(wp.resolve()), "window_sha256": a.child.sha(wp), "command": command, "terminal": deepcopy(terminal),
                       "launch_delay_upper_bound_seconds": terminal["pre_spawn"]["launch_delay_upper_bound_seconds"],
                       "pre_spawn_checked_utc": terminal["pre_spawn"]["checked_utc"]}
            if case == "source_changed": receipt["sources_sha256"]["pilot/resources.py"] = "0" * 64
            rp = output.with_name(output.name + "-readiness-launch.json"); rp.write_text(json.dumps(receipt), encoding="utf-8")
            tp = output.with_name(output.name + "-exit.json"); tp.write_text(json.dumps(terminal), encoding="utf-8")
            (output / "manifest.json").write_text(json.dumps({"git_commit": commit}), encoding="utf-8")
            (output / "summary.json").write_text(json.dumps({"elapsed_seconds": .25}), encoding="utf-8")
            if case == "changed_log": log.write_text("altered", encoding="utf-8")
            artifact = {"status": "completed", "calls": 3, "decision": "consider_separate_execution_amendment", "evidence_kind": "software_fixture"}
            accept = case in ("valid", "earlier_failed_spot")
            with patch.object(a.child, "audit", return_value=artifact) as audit:
                try:
                    result = a.adjudicate(output, digest, allow_fixture=True)
                except ValueError:
                    assert not accept, case
                else:
                    assert accept, case
                    assert result["external"]["exit_code"] == 0 and result["external"]["readiness_samples"] == 61
                    assert result["spot_readings"] == len(logged)
                audit.assert_called_once_with(output, digest, allow_fixture=True)
            passed.append(case)
    print(json.dumps({"scope": "synthetic external receipts plus mocked completed artifact audit; no actual window or child", "count": len(passed), "passed": passed}, indent=2))


if __name__ == "__main__":
    main()
