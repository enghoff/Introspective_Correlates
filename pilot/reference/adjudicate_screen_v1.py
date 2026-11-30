"""Joint adjudication for capability screen v1: child raw audit plus every external launch record.

Fixed before any window. Checks the windows consumed (all earlier ones withheld without launch,
the last one complete, ready and launched), the receipt-source-commit bindings, the pre-spawn age,
the external exit record and console, and the D:/ic-data inventory for this protocol.
"""

import argparse
import json
import math
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "pilot/reference"), str(ROOT / "pilot/screen")]
import launch_screen_v1 as wrapper
import run_screen_v1 as child


def load(path):
    return child.strict_loads(Path(path).read_text(encoding="utf-8"))


def inventory(output):
    pattern = re.compile(rf"^{re.escape(output.name)}(|\.log|-exit\.json|-window[1-3]-(headroom|receipt)\.json|-window[1-3]-withheld\.log)$")
    names = sorted(p.name for p in output.parent.glob(wrapper.PREFIX + "*"))
    extra = [n for n in names if not pattern.match(n)]
    if extra:
        raise ValueError(f"unexpected capability-screen records: {extra}")
    return names


def check_window(window, floor):
    samples = window["samples"]
    times = [s["elapsed_seconds"] for s in samples]
    free = [s["available_physical_bytes"] for s in samples]
    if (window["ready"] is not True or window["complete_window"] is not True or type(window["threshold_bytes"]) is not int
            or window["threshold_bytes"] != floor or len(samples) != 61
            or any(type(v) not in (int, float) or not math.isfinite(v) or v < 0 for v in times)
            or any(type(v) is not int or v < floor for v in free)
            or times[-1] - times[0] < 30 or any(not .45 <= b - a <= .75 for a, b in zip(times, times[1:]))
            or window["minimum_free_bytes"] != min(free) or window["maximum_free_bytes"] != max(free)):
        raise ValueError("invalid launched readiness window")
    return min(free)


def external(output, digest, manifest):
    n_used = [n for n in range(1, wrapper.MAX_WINDOWS + 2) if wrapper.window_paths(output, n)[1].exists()]
    if not n_used or n_used != list(range(1, len(n_used) + 1)) or len(n_used) > wrapper.MAX_WINDOWS:
        raise ValueError("window receipts missing, non-contiguous or over the limit")
    receipts = [load(wrapper.window_paths(output, n)[1]) for n in n_used]
    for n, earlier in zip(n_used[:-1], receipts[:-1]):
        if earlier["model_launched"] is not False or earlier["window_index"] != n:
            raise ValueError("an earlier window launched a model")
    receipt = receipts[-1]
    window_path = wrapper.window_paths(output, n_used[-1])[0]
    terminal_path = output.with_name(output.name + "-exit.json")
    window, terminal = load(window_path), load(terminal_path)
    if (receipt["model_launched"] is not True or receipt["window_index"] != n_used[-1]
            or type(receipt["readiness_native_status"]) is not int or receipt["readiness_native_status"] != 0
            or receipt["code_commit"] != manifest["git_commit"] or receipt["sources_sha256"] != wrapper.sources()
            or Path(receipt["window_path"]).resolve() != window_path or receipt["window_sha256"] != child.sha(window_path)
            or type(receipt["spot_available_bytes"]) is not int or receipt["spot_available_bytes"] < wrapper.SPOT_FLOOR):
        raise ValueError("invalid readiness/launch identity")
    minimum = check_window(window, wrapper.WINDOW_FLOOR)
    command = [sys.executable, str(wrapper.CHILD), "--model-dir", "D:/ic-data/qwen-1.5b-instruct", "--output", str(output)]
    if (terminal["command"] != command or receipt["command"] != command or not child.exact(terminal, receipt["terminal"])
            or terminal["captured_manifest_sha256"] != digest
            or terminal["launcher_sha256"] != child.sha(ROOT / "pilot/reference/launch.py")
            or terminal["console_sha256"] != child.sha(output.with_suffix(".log"))):
        raise ValueError("invalid external terminal binding")
    if (type(terminal["exit_code"]) is not int or terminal["exit_code"] != 0 or terminal["timed_out"] is not False
            or terminal["child_reaped"] is not True or terminal["timeout_seconds"] != wrapper.TIMEOUT
            or type(terminal["pid"]) is not int or terminal["pid"] <= 0
            or type(terminal["elapsed_seconds"]) not in (int, float) or not math.isfinite(terminal["elapsed_seconds"])
            or not 0 <= terminal["elapsed_seconds"] < wrapper.TIMEOUT):
        raise ValueError("external exit/timeout outcome makes the attempt incomplete")
    pre = terminal["pre_spawn"]
    age = pre["launch_delay_upper_bound_seconds"]
    if (pre["window_sha256"] != child.sha(window_path) or type(age) not in (int, float) or not math.isfinite(age)
            or not 0 <= age <= wrapper.MAX_DELAY or not child.exact(age, receipt["launch_delay_upper_bound_seconds"])
            or pre["checked_utc"] != receipt["pre_spawn_checked_utc"]):
        raise ValueError("invalid immediate pre-spawn freshness")
    paths = [*(p for n in n_used for p in wrapper.window_paths(output, n)), terminal_path, output.with_suffix(".log")]
    return {"windows_used": len(n_used), "readiness_samples": 61, "readiness_floor_bytes": wrapper.WINDOW_FLOOR,
            "minimum_free_bytes": minimum, "spot_available_bytes": receipt["spot_available_bytes"], "exit_code": 0,
            "timed_out": False, "elapsed_seconds": terminal["elapsed_seconds"], "launch_age_upper_bound_seconds": age,
            "external_records_sha256": {str(p): child.sha(p) for p in paths if p.exists()}}


def adjudicate(output, digest, *, allow_fixture=False, audit=None):
    if Path(output).resolve() != wrapper.ATTEMPT.resolve():
        raise ValueError("this protocol permits only the named output")
    output = wrapper.ATTEMPT.resolve()
    scientific = (audit or child.audit)(output, digest, allow_fixture=allow_fixture)
    try:
        manifest = load(output / "manifest.json")
        records = external(output, digest, manifest)
        names = inventory(output)
    except (KeyError, TypeError, IndexError, FileNotFoundError) as error:
        raise ValueError(f"malformed external evidence: {error!r}") from error
    return {"scientific_audit": scientific, "external": records, "inventory": names,
            "scope": "child raw audit plus external launch records; interpretation follows docs/capability-screen-v1.md"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--audit", required=True, type=Path)
    parser.add_argument("--manifest-sha256", required=True)
    args = parser.parse_args()
    print(json.dumps(adjudicate(args.audit, args.manifest_sha256), indent=2))


if __name__ == "__main__":
    main()
