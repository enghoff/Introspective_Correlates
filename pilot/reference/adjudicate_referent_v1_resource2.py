"""Mandatory joint adjudication for the owner-directed referent/payload resource2 attempt.

Runs the unchanged scientific child audit, then checks every external record the child
audit cannot see: readiness window, receipt, spot log, reservation, exit record, console,
source and commit bindings, and the D:/ic-data inventory. Criteria are fixed here before
the window. Lives outside pilot/referent/ so the child's source inventory is unchanged.
"""

import argparse
from datetime import datetime, timezone
import json
import math
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "pilot/reference"), str(ROOT / "pilot/referent")]
import launch_referent_v1_resource2 as wrapper
import run_referent_v1 as child

EARLIEST_UTC = datetime(2026, 11, 30, 15, 0, tzinfo=timezone.utc)  # 20:30 IST, before this freeze
ALLOWED_OTHER = {"referent-payload-v1-analysis", "referent-payload-v1-preparation",
                 "referent-payload-v1-qwen15-attempt1-headroom.json", "referent-payload-v1-qwen15-attempt1-readiness-launch.json",
                 "referent-payload-v1-qwen15-resource1-headroom.json", "referent-payload-v1-qwen15-resource1-readiness-launch.json"}


def load(path):
    return child.strict_loads(Path(path).read_text(encoding="utf-8"))


def inventory(output):
    own = output.name
    names = sorted(p.name for p in output.parent.glob("referent-payload-v1-*"))
    extra = [n for n in names if n not in ALLOWED_OTHER and not (n == own or n.startswith(own + "-") or n.startswith(own + "."))]
    if extra:
        raise ValueError(f"other referent/payload records exist: {extra}")
    return names


def external(output, digest, manifest):
    window_path = output.with_name(output.name + "-headroom.json")
    receipt_path = output.with_name(output.name + "-readiness-launch.json")
    terminal_path = output.with_name(output.name + "-exit.json")
    window, receipt, terminal = load(window_path), load(receipt_path), load(terminal_path)
    if (receipt["model_launched"] is not True or type(receipt["readiness_native_status"]) is not int
            or receipt["readiness_native_status"] != 0 or receipt["code_commit"] != manifest["git_commit"]
            or receipt["sources_sha256"] != wrapper.sources()
            or Path(receipt["window_path"]).resolve() != window_path or receipt["window_sha256"] != child.sha(window_path)):
        raise ValueError("invalid readiness/launch identity")
    samples = window["samples"]; floor = wrapper.WINDOW_FLOOR
    if (window["ready"] is not True or window["complete_window"] is not True
            or type(window["threshold_bytes"]) is not int or window["threshold_bytes"] != floor or len(samples) != 61):
        raise ValueError("invalid complete readiness window")
    times = [s["elapsed_seconds"] for s in samples]; free = [s["available_physical_bytes"] for s in samples]
    if (any(type(v) not in (int, float) or not math.isfinite(v) or v < 0 for v in times)
            or any(type(v) is not int or v < floor for v in free)
            or times[-1] - times[0] < 30 or any(not .45 <= b - a <= .75 for a, b in zip(times, times[1:]))
            or window["minimum_free_bytes"] != min(free) or window["maximum_free_bytes"] != max(free)):
        raise ValueError("invalid readiness samples")
    command = [sys.executable, str(wrapper.CHILD), "--model-dir", "D:/ic-data/qwen-1.5b-instruct", "--output", str(output)]
    if (terminal["command"] != command or receipt["command"] != command
            or not child.exact(terminal, receipt["terminal"])
            or terminal["captured_manifest_sha256"] != digest or terminal["launcher_sha256"] != child.sha(ROOT / "pilot/reference/launch.py")
            or terminal["console_sha256"] != child.sha(output.with_suffix(".log"))):
        raise ValueError("invalid external terminal binding")
    if (type(terminal["exit_code"]) is not int or terminal["exit_code"] != 0
            or terminal["timed_out"] is not False or terminal["child_reaped"] is not True
            or type(terminal["timeout_seconds"]) is not int or terminal["timeout_seconds"] != wrapper.TIMEOUT
            or type(terminal["pid"]) is not int or terminal["pid"] <= 0
            or type(terminal["elapsed_seconds"]) not in (int, float)
            or not math.isfinite(terminal["elapsed_seconds"]) or not 0 <= terminal["elapsed_seconds"] < wrapper.TIMEOUT):
        raise ValueError("external exit/timeout/resource outcome makes the attempt incomplete")
    pre = terminal["pre_spawn"]; age = pre["launch_delay_upper_bound_seconds"]
    if (pre["window_sha256"] != child.sha(window_path) or type(age) not in (int, float)
            or not math.isfinite(age) or not 0 <= age <= wrapper.MAX_DELAY
            or not child.exact(age, receipt["launch_delay_upper_bound_seconds"]) or pre["checked_utc"] != receipt["pre_spawn_checked_utc"]):
        raise ValueError("invalid immediate pre-spawn freshness")
    spots = spot_log(output, receipt, window)
    return {"readiness_samples": 61, "readiness_floor_bytes": floor, "minimum_free_bytes": min(free),
            "exit_code": 0, "timed_out": False, "child_reaped": True, "elapsed_seconds": terminal["elapsed_seconds"],
            "launch_age_upper_bound_seconds": age, **spots,
            "external_records_sha256": {str(p): child.sha(p) for p in (window_path, receipt_path, terminal_path, output.with_suffix(".log"))}}


def spot_log(output, receipt, window):
    spots_path = output.with_name(output.name + "-spots.jsonl")
    if Path(receipt["spots_path"]).resolve() != spots_path or child.sha(spots_path) != receipt["spots_sha256"]:
        raise ValueError("spot log changed after the window started")
    spots = [child.strict_loads(line) for line in spots_path.read_text(encoding="utf-8").splitlines()]
    if not spots or len(spots) > wrapper.MAX_SPOTS:
        raise ValueError("spot count outside disposition")
    times = [datetime.fromisoformat(s["measured_utc"]) for s in spots]
    if (any(s["index"] != i for i, s in enumerate(spots))
            or any((b - a).total_seconds() < wrapper.MIN_SPACING_SECONDS for a, b in zip(times, times[1:]))
            or times[0] < EARLIEST_UTC or times[-1] >= wrapper.DEADLINE_UTC
            or any(s["spot_floor_bytes"] != wrapper.SPOT_FLOOR or s["code_commit"] != receipt["code_commit"] for s in spots)):
        raise ValueError("spot sequence violates index, spacing, deadline, floor or commit")
    passed = [s for s in spots if s["passed"] is not False]
    record = receipt["spot"]
    if (len(passed) != 1 or passed[0] is not spots[-1] or not child.exact(spots[-1], record)
            or record["passed"] is not True or type(record["available_physical_bytes"]) is not int
            or record["available_physical_bytes"] < wrapper.SPOT_FLOOR
            or any(type(s["available_physical_bytes"]) is not int or s["available_physical_bytes"] >= wrapper.SPOT_FLOOR for s in spots[:-1])):
        raise ValueError("invalid spot precondition")
    reservation_path = output.with_name(output.name + "-reservation.json")
    if not child.exact(load(reservation_path), {"spot": record, "spots_sha256": receipt["spots_sha256"]}):
        raise ValueError("reservation does not match the passing spot")
    gap = (datetime.fromisoformat(window["started_utc"]) - times[-1]).total_seconds()
    if not 0 <= gap <= 60:
        raise ValueError("passing spot does not immediately precede the window")
    return {"spot_precondition": record, "spot_readings": len(spots), "failed_spots": len(spots) - 1,
            "spot_to_window_seconds": gap, "spots_sha256": receipt["spots_sha256"], "reservation_sha256": child.sha(reservation_path)}


def adjudicate(output, digest, *, allow_fixture=False, audit=None):
    output = Path(output)
    if output.resolve() != wrapper.ATTEMPT.resolve():
        raise ValueError("this disposition permits only the named resource2 output")
    output = wrapper.ATTEMPT.resolve()
    scientific = (audit or child.audit)(output, digest, allow_fixture=allow_fixture)
    try:
        manifest = load(output / "manifest.json")
        records = external(output, digest, manifest)
        names = inventory(output)
    except (KeyError, TypeError, IndexError, FileNotFoundError) as error:
        raise ValueError(f"malformed external evidence: {error!r}") from error
    return {"scientific_audit": scientific, "external": records, "referent_inventory": names,
            "scope": "child audit plus external resource2 records; scientific interpretation follows the frozen protocol",
            "resource_disposition": "docs/referent-payload-resource-disposition-v2.md"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--audit", required=True, type=Path)
    parser.add_argument("--manifest-sha256", required=True)
    args = parser.parse_args()
    print(json.dumps(adjudicate(args.audit, args.manifest_sha256), indent=2))


if __name__ == "__main__":
    main()
