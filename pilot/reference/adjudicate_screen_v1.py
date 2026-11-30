"""Joint adjudication for capability screen v1: child raw audit plus every external launch record.

Fixed before any window. For the adjudicated attempt it checks every consumed window (earlier ones
withheld without launch and fully bound; the last complete, ready and launched), receipt-source-commit
bindings, pre-spawn age, the exit record and console, and the exact D:/ic-data inventory. Attempt 2
is accepted only when attempt 1 launched with unchanged sources and ended by a resource-only stop.
"""

import argparse
import json
import math
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "pilot/reference"), str(ROOT / "pilot/screen")]
import launch_screen_v1 as wrapper
import run_screen_v1 as child


def load(path):
    return child.strict_loads(Path(path).read_text(encoding="utf-8"))


def check_window(window, floor, *, ready):
    """Recompute the helper's complete/ready flags from its samples and require the expected readiness."""
    samples = window["samples"]
    times = [s["elapsed_seconds"] for s in samples]
    free = [s["available_physical_bytes"] for s in samples]
    if (type(window["threshold_bytes"]) is not int or window["threshold_bytes"] != floor or len(samples) != 61
            or any(type(v) not in (int, float) or not math.isfinite(v) or v < 0 for v in times)
            or any(type(v) is not int or v < 0 for v in free)
            or window["minimum_free_bytes"] != min(free) or window["maximum_free_bytes"] != max(free)):
        raise ValueError("invalid readiness window record")
    complete = times[-1] - times[0] >= 30 and all(.45 <= b - a <= .75 for a, b in zip(times, times[1:]))
    if (window["complete_window"] is not complete or window["ready"] is not (complete and min(free) >= floor)
            or window["ready"] is not ready):
        raise ValueError("readiness flags contradict samples or expected outcome")
    return min(free)


def consumed_windows(output, attempt, commit, sources):
    """Validate every consumed window of one attempt; return (receipts, expected record names)."""
    used = wrapper.used_windows(output)
    if not used or len(used) > wrapper.MAX_WINDOWS:
        raise ValueError("window records missing or over the limit")
    receipts, names = [], set()
    for n in used:
        window_path, receipt_path = wrapper.window_paths(output, n)
        window, receipt = load(window_path), load(receipt_path)
        last = n == used[-1]
        if (receipt["window_index"] != n or receipt["attempt"] != attempt
                or receipt["code_commit"] != commit or receipt["sources_sha256"] != sources
                or Path(receipt["window_path"]).resolve() != window_path or receipt["window_sha256"] != child.sha(window_path)
                or type(receipt["spot_available_bytes"]) is not int or receipt["spot_available_bytes"] < wrapper.SPOT_FLOOR
                or receipt["spot_floor_bytes"] != wrapper.SPOT_FLOOR or type(receipt["readiness_native_status"]) is not int):
            raise ValueError(f"invalid binding for window {n}")
        names.update({window_path.name, receipt_path.name})
        if last and receipt["model_launched"] is True:
            if receipt["readiness_native_status"] != 0:
                raise ValueError("launched window was not ready")
            check_window(window, wrapper.WINDOW_FLOOR, ready=True)
        elif receipt["model_launched"] is False:
            if receipt["readiness_native_status"] != 0:
                check_window(window, wrapper.WINDOW_FLOOR, ready=False)
                if "command" in receipt or "launch_withheld_reason" in receipt:
                    raise ValueError("a not-ready window recorded a launch request")
            else:
                check_window(window, wrapper.WINDOW_FLOOR, ready=True)
                if receipt.get("launch_withheld_reason") not in ("last readiness sample too old", "source or commit changed before spawn"):
                    raise ValueError(f"ready window {n} neither launched nor validly withheld")
                withheld = output.with_name(f"{output.name}-window{n}-withheld.log")
                if ("withheld_log_sha256" not in receipt or not withheld.exists()
                        or child.sha(withheld) != receipt["withheld_log_sha256"]):
                    raise ValueError("a ready-but-withheld window must keep its bound console")
                names.add(withheld.name)
        else:
            raise ValueError(f"window {n} launch state invalid")
        receipts.append(receipt)
    if any(r["model_launched"] for r in receipts[:-1]):
        raise ValueError("an earlier window launched a model")
    return receipts, names


def terminal_record(output, receipt, digest=None):
    log, exit_path = wrapper.terminal_paths(output)
    terminal = load(exit_path)
    command = [sys.executable, str(wrapper.CHILD), "--model-dir", "D:/ic-data/qwen-1.5b-instruct", "--output", str(output)]
    if (terminal["command"] != command or receipt["command"] != command or not child.exact(terminal, receipt["terminal"])
            or terminal["launcher_sha256"] != child.sha(ROOT / "pilot/reference/launch.py")
            or terminal["console_sha256"] != child.sha(log) or terminal["timeout_seconds"] != wrapper.TIMEOUT
            or type(terminal["pid"]) is not int or terminal["pid"] <= 0 or terminal["child_reaped"] is not True
            or type(terminal["elapsed_seconds"]) not in (int, float) or not math.isfinite(terminal["elapsed_seconds"])
            or terminal["elapsed_seconds"] < 0):
        raise ValueError("invalid external terminal binding")
    if digest is not None and terminal["captured_manifest_sha256"] != digest:
        raise ValueError("captured manifest digest differs")
    pre = terminal["pre_spawn"]
    age = pre["launch_delay_upper_bound_seconds"]
    if (pre["window_sha256"] != receipt["window_sha256"] or type(age) not in (int, float) or not math.isfinite(age)
            or not 0 <= age <= wrapper.MAX_DELAY or not child.exact(age, receipt["launch_delay_upper_bound_seconds"])
            or pre["checked_utc"] != receipt["pre_spawn_checked_utc"]):
        raise ValueError("invalid immediate pre-spawn freshness")
    return terminal, {log.name, exit_path.name}


def validate_attempt1(sources):
    """Attempt 1 must have launched with these sources and ended by a resource-only stop; bind its records."""
    first = wrapper.ATTEMPTS[0].resolve()
    used = wrapper.used_windows(first)
    if not used:
        raise ValueError("attempt 1 has no windows")
    commit1 = load(wrapper.window_paths(first, used[-1])[1])["code_commit"]
    receipts1, names1 = consumed_windows(first, 1, commit1, sources)
    if receipts1[-1]["model_launched"] is not True:
        raise ValueError("attempt 1 never launched")
    terminal1, tnames1 = terminal_record(first, receipts1[-1], digest=load(wrapper.terminal_paths(first)[1])["captured_manifest_sha256"])
    if not (terminal1["timed_out"] is True or terminal1["exit_code"] == wrapper.RESOURCE_EXIT):
        raise ValueError("attempt 1 did not end by a resource-only stop")
    captured = terminal1["captured_manifest_sha256"]
    if captured is not None and (not (first / "manifest.json").is_file() or child.sha(first / "manifest.json") != captured):
        raise ValueError("attempt-1 partial output missing or changed")
    files = ({p.relative_to(first).as_posix(): child.sha(p) for p in sorted(first.rglob("*")) if p.is_file()}
             if first.exists() else {})
    names = names1 | tnames1 | ({first.name} if first.exists() else set())
    prior = {"exit_code": terminal1["exit_code"], "timed_out": terminal1["timed_out"], "windows_used": len(receipts1),
             "code_commit": commit1, "captured_manifest_sha256": captured, "partial_output_files_sha256": files}
    return prior, names


def external(output, digest, manifest):
    index = wrapper.attempt_index(output)
    commit, sources = manifest["git_commit"], wrapper.sources()
    expected = {output.name}
    prior = None
    if index == 1:
        prior, names1 = validate_attempt1(sources)
        expected |= names1
    receipts, names = consumed_windows(output, index + 1, commit, sources)
    receipt = receipts[-1]
    if receipt["model_launched"] is not True:
        raise ValueError("adjudicated attempt never launched")
    terminal, tnames = terminal_record(output, receipt, digest)
    if (type(terminal["exit_code"]) is not int or terminal["exit_code"] != 0 or terminal["timed_out"] is not False
            or not terminal["elapsed_seconds"] < wrapper.TIMEOUT):
        raise ValueError("external exit/timeout outcome makes the attempt incomplete")
    summary = load(output / "summary.json")
    if not summary["elapsed_scoring_seconds"] <= terminal["elapsed_seconds"]:
        raise ValueError("child scoring time exceeds the external process lifetime")
    expected |= names | tnames
    actual = {p.name for p in output.parent.glob(wrapper.PREFIX + "*")}
    if actual != expected:
        raise ValueError(f"inventory differs: extra {sorted(actual - expected)}, missing {sorted(expected - actual)}")
    paths = sorted(p for p in output.parent.glob(wrapper.PREFIX + "*") if p.is_file())
    window = load(wrapper.window_paths(output, receipt["window_index"])[0])
    return {"attempt": index + 1, "prior_attempt": prior, "windows_used": len(receipts), "readiness_samples": 61,
            "readiness_floor_bytes": wrapper.WINDOW_FLOOR, "minimum_free_bytes": min(s["available_physical_bytes"] for s in window["samples"]),
            "spot_available_bytes": receipt["spot_available_bytes"], "exit_code": 0, "timed_out": False,
            "elapsed_seconds": terminal["elapsed_seconds"],
            "launch_age_upper_bound_seconds": terminal["pre_spawn"]["launch_delay_upper_bound_seconds"],
            "inventory": sorted(actual), "external_records_sha256": {str(p): child.sha(p) for p in paths}}


def adjudicate(output, digest, *, allow_fixture=False, audit=None):
    index = wrapper.attempt_index(output)
    output = wrapper.ATTEMPTS[index].resolve()
    scientific = (audit or child.audit)(output, digest, allow_fixture=allow_fixture)
    try:
        manifest = load(output / "manifest.json")
        records = external(output, digest, manifest)
    except (KeyError, TypeError, IndexError, FileNotFoundError, StopIteration) as error:
        raise ValueError(f"malformed external evidence: {error!r}") from error
    return {"scientific_audit": scientific, "external": records,
            "scope": "child raw audit plus external launch records; interpretation follows docs/capability-screen-v1.md"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--audit", required=True, type=Path)
    parser.add_argument("--manifest-sha256", required=True)
    args = parser.parse_args()
    print(json.dumps(adjudicate(args.audit, args.manifest_sha256), indent=2))


if __name__ == "__main__":
    main()
