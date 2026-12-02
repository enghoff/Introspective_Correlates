"""Combined adjudication for the graded explicit-history report contrast v1: exit records plus the strict raw audit.

A copy of pilot/report_redesign/adjudicate_redesign.py (itself a copy of pilot/screen_olmo/adjudicate_pod.py) with
only the launcher module, child name, bound launcher path and runner changed.

validate_record    one attempt's exit record against its retained console, output, stop files, the fixed child
                   command, the session chronology and the bound CUDA preflight record.
validate_attempt1  attempt 1 as a resource-only stop: a guard exit 75 whose retained resource-stop.json names a
                   resource reason with measurements that actually cross that threshold (and no guard fault), or
                   the backstop; with unchanged commit and sources (used by the launcher before attempt 2).
adjudicate         all records; continuity between attempts; the final attempt completed normally; the captured
                   manifest equals the retained manifest and the console's report; the manifest's commit and
                   sources equal the launcher's; scoring fits inside the external lifetime; the child audit
                   reconstructs everything; the sibling inventory is exact.
Run: python -B pilot/graded_contrast/adjudicate_graded.py <attempt-1 output> <model-dir> [--weights-absent]
"""

import argparse
from datetime import datetime, timedelta
import json
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "screen_olmo"), str(HERE.parent / "screen"), str(HERE.parent)]

import launch_graded as lp
import pod_guard

STOP_FILES = ("resource-stop.json", "guard-fault.json")
CLOCK_SLACK = 5.0


def load_record(output):
    path = lp.exit_path(output)
    if not path.exists():
        raise ValueError(f"missing exit record for {output.name}")
    return json.loads(path.read_text(encoding="utf-8"))


def resource_breach(stop):
    """True only if the recorded measurements cross the threshold the stop names."""
    m = stop.get("measurements") or {}
    reason = stop.get("reason")
    try:
        if reason == "runtime_cap":
            return m["elapsed_seconds"] >= pod_guard.MAX_SECONDS
        if reason == "host_memory_floor":
            return m["host_available"] < pod_guard.MIN_HOST_AVAILABLE
        if reason == "gpu_memory_floor":
            return m["gpu_free"] < pod_guard.MIN_GPU_FREE
    except (KeyError, TypeError):
        return False
    return False


def validate_record(record, output, attempt, attempts):
    if set(record) != lp.RECORD_KEYS:
        raise ValueError(f"exit record fields differ for attempt {attempt}")
    if record["attempt"] != attempt or Path(record["output"]).name != output.name:
        raise ValueError("exit record names the wrong attempt or output")
    cmd = record["command"]
    if (len(cmd) != 7 or cmd[1] != "-B" or Path(cmd[2]).name != "run_graded.py" or cmd[3] != "--model-dir"
            or cmd[5] != "--output" or Path(cmd[6]).name != output.name or Path(cmd[0]).name not in ("python", "python3", "python.exe")):
        raise ValueError("exit record command is not the fixed child command")
    if record["child_reaped"] is not True or type(record["exit_code"]) is not int:
        raise ValueError("child not reaped or exit code missing")
    if lp.sha(lp.log_path(output)) != record["console_sha256"]:
        raise ValueError("console changed since exit")
    if re.fullmatch("[0-9a-f]{40}", record["commit"]) is None:
        raise ValueError("invalid commit in exit record")
    if record["launcher_sha256"] != record["sources_sha256"].get("pilot/graded_contrast/launch_graded.py"):
        raise ValueError("launcher identity is not the bound launcher source")
    if record["environment"].get("child_env") != lp.CHILD_ENV:
        raise ValueError("child environment differs from the fixed environment")
    # chronology against the session deadline
    started, ended = datetime.fromisoformat(record["started_utc"]), datetime.fromisoformat(record["ended_utc"])
    deadline = datetime.fromisoformat(record["session_deadline_utc"])
    wall = (ended - started).total_seconds()
    if (not 0 <= record["elapsed_seconds"] <= wall + CLOCK_SLACK or wall > record["elapsed_seconds"] + CLOCK_SLACK
            or not 0 < record["timeout_seconds"] <= min(lp.TIMEOUT, record["remaining_seconds_at_spawn"])
            or record["remaining_seconds_at_spawn"] < lp.MIN_CHILD_SECONDS
            or started + timedelta(seconds=record["timeout_seconds"]) > deadline - timedelta(seconds=lp.EXPORT_RESERVE - CLOCK_SLACK)
            or ended > deadline):
        raise ValueError("exit record timing is inconsistent with its session deadline")
    # retained evidence
    if lp.inventory(output) != record["output_inventory"]:
        raise ValueError(f"attempt {attempt} output changed or not retained since exit")
    retained_stops = {name: json.loads((output / name).read_text(encoding="utf-8"))
                      for name in STOP_FILES if (output / name).exists()}
    if retained_stops != record["stop_records"]:
        raise ValueError("exit record stop records differ from the retained stop files")
    at_exit = record["manifest_sha256_at_exit"]
    if at_exit != record["output_inventory"].get("manifest.json"):
        raise ValueError("manifest digest at exit does not match the retained manifest")
    preflight = lp.preflight_path(attempts)
    if not preflight.exists() or lp.sha(preflight) != record["cuda_preflight_sha256"]:
        raise ValueError("CUDA preflight record missing or changed since launch")
    if json.loads(preflight.read_text(encoding="utf-8")).get("passes") is not True:
        raise ValueError("bound CUDA preflight did not pass")
    if not lp.preflight_identity_ok(json.loads(preflight.read_text(encoding="utf-8"))):
        raise ValueError("bound CUDA preflight was not run on the selected checkpoint and pinned files")
    return record


def validate_attempt1(attempts, current_commit, current_sources):
    first = attempts[0]
    record = validate_record(load_record(first), first, 1, attempts)
    stops = record["stop_records"]
    if "guard-fault.json" in stops:
        raise ValueError("attempt 1 recorded a guard fault; no resource-only retry")
    resource_exit = (record["exit_code"] == pod_guard.RESOURCE_EXIT and record["timed_out"] is False
                     and "resource-stop.json" in stops and resource_breach(stops["resource-stop.json"]))
    backstop = (record["timed_out"] is True and record["exit_code"] != 0
                and record["elapsed_seconds"] >= record["timeout_seconds"] - CLOCK_SLACK)
    if not (resource_exit or backstop):
        raise ValueError("attempt 1 was not a resource-only stop")
    if record["commit"] != current_commit or record["sources_sha256"] != current_sources:
        raise ValueError("commit or sources changed since attempt 1")
    return record


def continuity(first, second):
    for key in ("commit", "sources_sha256", "launcher_sha256", "session_deadline_utc", "cuda_preflight_sha256"):
        if first[key] != second[key]:
            raise ValueError(f"attempt 2 changed {key}")
    if first["command"][0] != second["command"][0] or first["command"][4] != second["command"][4]:
        raise ValueError("attempt 2 changed interpreter or model directory")
    for key in ("nvidia_smi", "pip_freeze_sha256", "python"):
        if first["environment"][key] != second["environment"][key]:
            raise ValueError(f"attempt 2 changed environment {key}")
    if datetime.fromisoformat(second["started_utc"]) < datetime.fromisoformat(first["ended_utc"]):
        raise ValueError("attempt 2 started before attempt 1 ended")


def adjudicate(attempts, model_dir, *, require_weights=True, model_dir_override=None):
    import run_graded as runner
    second_used = lp.exit_path(attempts[1]).exists() or attempts[1].exists() or lp.log_path(attempts[1]).exists()
    used = attempts[:2] if second_used else attempts[:1]
    records = [validate_record(load_record(out), out, i + 1, attempts) for i, out in enumerate(used)]
    if second_used:
        validate_attempt1(attempts, records[1]["commit"], records[1]["sources_sha256"])
        continuity(records[0], records[1])
    final, output = records[-1], used[-1]
    if final["exit_code"] != 0 or final["timed_out"] is not False or final["stop_records"]:
        raise ValueError(f"final attempt {len(used)} did not complete (exit {final['exit_code']}, "
                         f"timed out {final['timed_out']}); preserve without interpreting")
    captured = final["captured_manifest_sha256"]
    console = lp.log_path(output).read_text(encoding="utf-8", errors="replace")
    reported = lp.MANIFEST_LINE.findall(console)
    if not captured or captured != lp.sha(output / "manifest.json") or not reported or reported[-1] != captured:
        raise ValueError("captured manifest digest does not match retained manifest and console report")
    manifest = json.loads((output / "manifest.json").read_text(encoding="utf-8"))
    signature = manifest.get("signature", {})
    bound = {**signature.get("executable_sources_sha256", {}), **signature.get("input_sources_sha256", {})}
    if manifest.get("git_commit") != final["commit"] or not bound or any(
            final["sources_sha256"].get(path) != digest for path, digest in bound.items()):
        raise ValueError("manifest commit or sources differ from the launcher's record")
    summary = json.loads((output / "summary.json").read_text(encoding="utf-8"))
    if not summary["elapsed_scoring_seconds"] <= final["elapsed_seconds"]:
        raise ValueError("scoring time exceeds the external child lifetime")
    child = runner.audit(output, captured, require_weights=require_weights, model_dir_override=model_dir_override or model_dir)
    expected = {lp.PREFLIGHT_NAME}
    for out in used:
        expected.update({out.name, lp.exit_path(out).name, lp.log_path(out).name})
    present = {p.name for p in output.parent.iterdir()
               if p.name.startswith(attempts[0].name) or p.name == lp.PREFLIGHT_NAME}
    if present != expected:
        raise ValueError(f"sibling inventory differs: extra {sorted(present - expected)}, missing {sorted(expected - present)}")
    preflight = json.loads(lp.preflight_path(attempts).read_text(encoding="utf-8"))
    return {"scientific_audit": child, "external": {
        "final_attempt": len(used), "exit_code": final["exit_code"], "timed_out": final["timed_out"],
        "elapsed_seconds": final["elapsed_seconds"], "timeout_seconds": final["timeout_seconds"],
        "remaining_seconds_at_spawn": final["remaining_seconds_at_spawn"],
        "session_deadline_utc": final["session_deadline_utc"], "gpu": final["environment"]["nvidia_smi"],
        "cuda_preflight": {k: preflight.get(k) for k in ("checks", "passes", "median_seconds", "device")},
        "attempt1_stop": records[0]["stop_records"] if second_used else None,
        "exit_records_sha256": {lp.exit_path(o).name: lp.sha(lp.exit_path(o)) for o in used},
        "inventory": sorted(expected)}}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("first_attempt", type=Path)
    parser.add_argument("model_dir", type=Path)
    parser.add_argument("--weights-absent", action="store_true")
    args = parser.parse_args()
    attempts = (args.first_attempt, args.first_attempt.with_name(args.first_attempt.name + "-attempt2"))
    print(json.dumps(adjudicate(attempts, args.model_dir, require_weights=not args.weights_absent), indent=1))


if __name__ == "__main__":
    main()
