"""Synthetic receipts for the referent/payload resource2 adjudicator (port of the mapped checks).

Original twelve cases plus named-output, spot-log digest, single passing spot,
spacing, timing, malformed-evidence and wrapper-source cases. No window or child runs.
"""

from copy import deepcopy
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import sys
import tempfile
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "pilot/reference"))
import adjudicate_referent_v1_resource2 as a

GiB = 1024 ** 3
WINDOW_START = datetime(2026, 11, 30, 15, 30, 0, tzinfo=timezone.utc)
ACCEPT = ("valid", "earlier_failed_spot", "allowed_preparation_dirs_present")
CASES = ("valid", "guard_exit", "timed_out", "not_reaped", "wrong_manifest", "stale",
         "source_changed", "commit_changed", "short_window", "low_sample", "bad_spacing", "changed_log",
         "original_wrapper_sources", "spot_low", "spot_missing_from_log", "spot_altered", "earlier_failed_spot",
         "earlier_failed_spot_other_commit", "earlier_passed_spot", "unnamed_output", "spot_after_window",
         "spot_stale_before_window", "earlier_lines_deleted", "spots_too_close", "receipt_missing_spot",
         "earlier_line_marked_failed_but_above_floor", "earlier_floor_field_altered", "earlier_line_too_old",
         "reservation_missing", "reservation_mismatch", "sibling_attempt3_window", "sibling_attempt3_output",
         "allowed_preparation_dirs_present", "timeout_field_changed", "elapsed_at_cap")


def line(index, when, free, commit="a" * 40):
    return {"index": index, "measured_utc": when.isoformat(), "available_physical_bytes": free,
            "spot_floor_bytes": 9 * GiB, "passed": free >= 9 * GiB, "code_commit": commit}


def main():
    passed = []
    for case in CASES:
        with tempfile.TemporaryDirectory(prefix="referent-resource2-adjudicate-") as scratch:
            name = "referent-payload-v1-qwen15-resource7" if case == "unnamed_output" else "referent-payload-v1-qwen15-resource2"
            output = Path(scratch) / name; output.mkdir(); digest = "b" * 64; commit = "a" * 40
            log = output.with_suffix(".log"); log.write_text("software fixture; no child ran\n", encoding="utf-8")
            window = {"evidence_kind": "software_fixture_no_real_readiness", "ready": True, "complete_window": True,
                      "started_utc": WINDOW_START.isoformat(),
                      "threshold_bytes": int(8.5 * GiB), "samples": [{"elapsed_seconds": i * .5, "available_physical_bytes": 9 * GiB} for i in range(61)],
                      "minimum_free_bytes": 9 * GiB, "maximum_free_bytes": 9 * GiB}
            if case == "short_window": window["samples"].pop()
            if case == "low_sample": window["samples"][30]["available_physical_bytes"] = int(8.5 * GiB) - 1
            if case == "bad_spacing": window["samples"][30]["elapsed_seconds"] += .3
            wp = output.with_name(output.name + "-headroom.json"); wp.write_text(json.dumps(window), encoding="utf-8")
            command = [sys.executable, str(a.wrapper.CHILD), "--model-dir", "D:/ic-data/qwen-1.5b-instruct", "--output", str(output.resolve())]
            terminal = {"evidence_kind": "software_fixture_no_real_child", "command": command, "pid": 123,
                        "exit_code": 75 if case == "guard_exit" else 0, "timed_out": case == "timed_out", "child_reaped": case != "not_reaped",
                        "timeout_seconds": 1200 if case == "timeout_field_changed" else 1800,
                        "elapsed_seconds": 1800. if case == "elapsed_at_cap" else 1., "captured_manifest_sha256": "c" * 64 if case == "wrong_manifest" else digest,
                        "launcher_sha256": a.child.sha(ROOT / "pilot/reference/launch.py"), "console_sha256": a.child.sha(log),
                        "pre_spawn": {"window_sha256": a.child.sha(wp), "launch_delay_upper_bound_seconds": 16. if case == "stale" else .1, "checked_utc": "2026-11-30T00:00:00+00:00"}}
            spot_time = {"spot_after_window": WINDOW_START + timedelta(days=7),
                         "spot_stale_before_window": WINDOW_START - timedelta(minutes=10)}.get(case, WINDOW_START - timedelta(seconds=.5))
            final = line(1 if case.startswith("earlier") else 0, spot_time, 9 * GiB - 1 if case == "spot_low" else 10 * GiB)
            earlier = []
            if case in ("earlier_failed_spot", "earlier_lines_deleted"):
                earlier = [line(0, spot_time - timedelta(minutes=10), 8 * GiB)]
            if case == "earlier_failed_spot_other_commit":
                earlier = [line(0, spot_time - timedelta(minutes=10), 6 * GiB, commit="d" * 40)]
            if case == "earlier_passed_spot":
                earlier = [line(0, spot_time - timedelta(minutes=10), 10 * GiB)]
            if case == "earlier_line_marked_failed_but_above_floor":
                earlier = [dict(line(0, spot_time - timedelta(minutes=10), 10 * GiB), passed=False)]
                final["index"] = 1
            if case == "earlier_floor_field_altered":
                earlier = [dict(line(0, spot_time - timedelta(minutes=10), 10 * GiB), passed=False, spot_floor_bytes=11 * GiB)]
                final["index"] = 1
            if case == "earlier_line_too_old":
                earlier = [line(0, spot_time - timedelta(days=31), 8 * GiB)]
                final["index"] = 1
            if case == "spots_too_close":
                earlier = [line(0, spot_time - timedelta(minutes=1), 8 * GiB)]
                final["index"] = 1
            logged = earlier + ([] if case == "spot_missing_from_log" else [final])
            sp = output.with_name(output.name + "-spots.jsonl")
            sp.write_text("".join(json.dumps(r) + "\n" for r in logged), encoding="utf-8")
            spots_sha256 = a.child.sha(sp)
            if case != "reservation_missing":
                reserved_spot = dict(final, available_physical_bytes=final["available_physical_bytes"] + 1) if case == "reservation_mismatch" else final
                output.with_name(output.name + "-reservation.json").write_text(json.dumps({"spot": reserved_spot, "spots_sha256": spots_sha256}), encoding="utf-8")
            if case == "sibling_attempt3_window":
                (Path(scratch) / "referent-payload-v1-qwen15-resource3-headroom.json").write_text("{}", encoding="utf-8")
            if case == "sibling_attempt3_output":
                (Path(scratch) / "referent-payload-v1-qwen15-resource3").mkdir()
            if case == "allowed_preparation_dirs_present":
                for allowed in a.ALLOWED_OTHER:
                    target = Path(scratch) / allowed
                    target.mkdir() if "." not in allowed else target.write_text("{}", encoding="utf-8")
            if case == "earlier_lines_deleted":
                sp.write_text(json.dumps(final) + "\n", encoding="utf-8")
            sources = a.wrapper.sources()
            if case == "original_wrapper_sources":
                import launch_referent_v1_resource as original
                sources = original.sources()
            receipt = {"evidence_kind": "software_fixture_no_real_launch", "model_launched": True, "readiness_native_status": 0,
                       "code_commit": "c" * 40 if case == "commit_changed" else commit, "sources_sha256": sources,
                       "spot": dict(final, available_physical_bytes=9 * GiB) if case == "spot_altered" else final,
                       "spots_path": str(sp.resolve()), "spots_sha256": spots_sha256,
                       "window_path": str(wp.resolve()), "window_sha256": a.child.sha(wp), "command": command, "terminal": deepcopy(terminal),
                       "launch_delay_upper_bound_seconds": terminal["pre_spawn"]["launch_delay_upper_bound_seconds"],
                       "pre_spawn_checked_utc": terminal["pre_spawn"]["checked_utc"]}
            if case == "source_changed": receipt["sources_sha256"]["pilot/resources.py"] = "0" * 64
            if case == "receipt_missing_spot": del receipt["spot"]
            rp = output.with_name(output.name + "-readiness-launch.json"); rp.write_text(json.dumps(receipt), encoding="utf-8")
            tp = output.with_name(output.name + "-exit.json"); tp.write_text(json.dumps(terminal), encoding="utf-8")
            (output / "manifest.json").write_text(json.dumps({"git_commit": commit}), encoding="utf-8")
            (output / "summary.json").write_text(json.dumps({"elapsed_seconds": .25}), encoding="utf-8")
            if case == "changed_log": log.write_text("altered", encoding="utf-8")
            artifact = {"status": "completed", "calls": 788, "evidence_kind": "software_fixture"}
            attempt = Path(scratch) / "referent-payload-v1-qwen15-resource2"
            calls = []
            def audit(out, dig, *, allow_fixture=False):
                calls.append((out, dig, allow_fixture))
                return artifact
            with patch.object(a.wrapper, "ATTEMPT", attempt):
                try:
                    result = a.adjudicate(output, digest, allow_fixture=True, audit=audit)
                except ValueError:
                    assert case not in ACCEPT, case
                else:
                    assert case in ACCEPT, case
                    ext = result["external"]
                    assert ext["exit_code"] == 0 and ext["readiness_samples"] == 61 and result["scientific_audit"] == artifact
                    assert ext["spot_readings"] == len(logged) and ext["failed_spots"] == len(logged) - 1
                    assert 0 <= ext["spot_to_window_seconds"] <= 60
                    assert "referent-payload-v1-qwen15-resource2-reservation.json" in result["referent_inventory"]
            passed.append(case)
    print(json.dumps({"scope": "synthetic external receipts plus mocked completed artifact audit; no actual window or child", "count": len(passed), "passed": passed}, indent=2))


if __name__ == "__main__":
    main()
