"""Combined adjudication for capability screen v1-olmo: external exit records plus the child's strict raw audit.

validate_record    one attempt's exit record against its console, output and policy.
validate_attempt1  attempt 1 as a resource-only stop with retained, digest-bound partial output (used by the
                   launcher before attempt 2, and again here).
adjudicate         the final attempt completed normally; its captured manifest equals the retained manifest
                   and the console's own report; scoring fits inside the external lifetime; the child audit
                   reconstructs everything; the sibling inventory is exact.
Run: python -B pilot/screen_olmo/adjudicate_pod.py <attempt-1 output> <model-dir> [--weights-absent]
"""

import argparse
import json
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "screen"), str(HERE.parent)]

import launch_pod as lp

RESOURCE_REASONS = {"runtime_cap", "host_memory_floor", "gpu_memory_floor"}


def load_record(output):
    path = lp.exit_path(output)
    if not path.exists():
        raise ValueError(f"missing exit record for {output.name}")
    return json.loads(path.read_text(encoding="utf-8"))


def validate_record(record, output, attempt):
    if set(record) != lp.RECORD_KEYS:
        raise ValueError(f"exit record fields differ for attempt {attempt}")
    if record["attempt"] != attempt or Path(record["output"]).name != output.name:
        raise ValueError("exit record names the wrong attempt or output")
    if (len(record["command"]) != 7 or Path(record["command"][2]).name != "run_screen_olmo.py"
            or record["command"][3:5] != ["--model-dir", record["command"][4]] or record["command"][5] != "--output"
            or Path(record["command"][6]).name != output.name):
        raise ValueError("exit record command is not the fixed child command")
    if record["child_reaped"] is not True or type(record["exit_code"]) is not int:
        raise ValueError("child not reaped or exit code missing")
    if not (0 < record["timeout_seconds"] <= lp.TIMEOUT) or record["elapsed_seconds"] < 0:
        raise ValueError("invalid timing in exit record")
    if lp.sha(lp.log_path(output)) != record["console_sha256"]:
        raise ValueError("console changed since exit")
    if re.fullmatch("[0-9a-f]{40}", record["commit"]) is None:
        raise ValueError("invalid commit in exit record")
    if lp.inventory(output) != record["output_inventory"]:
        raise ValueError(f"attempt {attempt} output changed or not retained since exit")
    at_exit = record["manifest_sha256_at_exit"]
    if at_exit is not None and record["output_inventory"].get("manifest.json") != at_exit:
        raise ValueError("manifest digest at exit does not match the retained manifest")
    return record


def validate_attempt1(attempts, current_commit, current_sources):
    first = attempts[0]
    record = validate_record(load_record(first), first, 1)
    stop = record["stop_records"].get("resource-stop.json")
    resource_exit = (record["exit_code"] == 75 and record["timed_out"] is False and stop is not None
                     and stop.get("reason") in RESOURCE_REASONS and "guard-fault.json" not in record["stop_records"])
    if not (resource_exit or record["timed_out"] is True):
        raise ValueError("attempt 1 was not a resource-only stop")
    if record["commit"] != current_commit or record["sources_sha256"] != current_sources:
        raise ValueError("commit or sources changed since attempt 1")
    return record


def adjudicate(attempts, model_dir, *, require_weights=True, model_dir_override=None):
    import run_screen_olmo as runner
    final_attempt = 2 if lp.exit_path(attempts[1]).exists() or attempts[1].exists() or lp.log_path(attempts[1]).exists() else 1
    used = attempts[:final_attempt]
    records = [validate_record(load_record(out), out, i + 1) for i, out in enumerate(used)]
    if final_attempt == 2:
        validate_attempt1(attempts, records[1]["commit"], records[1]["sources_sha256"])
    final, output = records[-1], used[-1]
    if final["exit_code"] != 0 or final["timed_out"] is not False:
        raise ValueError(f"final attempt {final_attempt} did not complete (exit {final['exit_code']}, "
                         f"timed out {final['timed_out']}); preserve without interpreting")
    captured = final["captured_manifest_sha256"]
    console = lp.log_path(output).read_text(encoding="utf-8", errors="replace")
    reported = lp.MANIFEST_LINE.findall(console)
    if not captured or captured != lp.sha(output / "manifest.json") or not reported or reported[-1] != captured:
        raise ValueError("captured manifest digest does not match retained manifest and console report")
    summary = json.loads((output / "summary.json").read_text(encoding="utf-8"))
    if not summary["elapsed_scoring_seconds"] <= final["elapsed_seconds"]:
        raise ValueError("scoring time exceeds the external child lifetime")
    child = runner.audit(output, captured, require_weights=require_weights, model_dir_override=model_dir_override or model_dir)
    parent = output.parent
    expected = set()
    for out in used:
        expected.update({out.name, lp.exit_path(out).name, lp.log_path(out).name})
    present = {p.name for p in parent.iterdir() if p.name.startswith(attempts[0].name)}
    if present != expected:
        raise ValueError(f"sibling inventory differs: extra {sorted(present - expected)}, missing {sorted(expected - present)}")
    return {"scientific_audit": child, "external": {
        "final_attempt": final_attempt, "exit_code": final["exit_code"], "timed_out": final["timed_out"],
        "elapsed_seconds": final["elapsed_seconds"], "timeout_seconds": final["timeout_seconds"],
        "session_deadline_utc": final["session_deadline_utc"], "gpu": final["environment"]["nvidia_smi"],
        "attempt1_stop": records[0]["stop_records"] if final_attempt == 2 else None,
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
