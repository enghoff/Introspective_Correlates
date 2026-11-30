"""One explicitly permitted additional mapped-engineering readiness window and bounded launch.

Copy of launch_mapped_cpu_v1.py with three changes: the resource supplement must be
frozen, a single same-helper spot reading must reach SPOT_FLOOR before any reserved
file is written, and the receipt binds the supplement and resource scripts too.
"""

from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "pilot/reference"), str(ROOT / "pilot/syntax"), str(ROOT / "pilot")]

import check_mapped_headroom as check_headroom
from launch import launch
import launch_mapped_cpu_v1 as base
from resources import ResourceGuard

PROTOCOL = ROOT / "docs/mapped-cpu-resource-disposition-v1.md"
BASE_PROTOCOL = base.PROTOCOL
CHILD = base.CHILD
TIMEOUT = base.TIMEOUT
MAX_DELAY = base.MAX_DELAY
SPOT_FLOOR = 7 * 1024 ** 3
FROZEN = "Status: frozen before installed-model inference."


class StaleReadiness(ValueError):
    pass


sha = base.sha
save = base.save


def sources():
    own = [Path(__file__), PROTOCOL, ROOT / "pilot/reference/adjudicate_mapped_cpu_v1_resource.py"]
    return {**base.sources(), **{p.resolve().relative_to(ROOT).as_posix(): sha(p) for p in own}}


def spot():
    free, _rss, _private = ResourceGuard().measure()
    return free


def main(output):
    output = output.resolve()
    window_path = output.with_name(output.name + "-headroom.json")
    receipt_path = output.with_name(output.name + "-readiness-launch.json")
    spots_path = output.with_name(output.name + "-spots.jsonl")
    reserved = [output, window_path, receipt_path, output.with_suffix(".log"), output.with_name(output.name + "-exit.json")]
    if any(path.exists() for path in reserved):
        raise ValueError("preserve existing attempt/window/launch records")
    if not output.parent.is_dir():
        raise ValueError("choose an existing local result parent")
    if FROZEN not in PROTOCOL.read_text(encoding="utf-8") or FROZEN not in BASE_PROTOCOL.read_text(encoding="utf-8"):
        raise ValueError("mapped resource supplement or base protocol remains unfrozen")
    if subprocess.check_output(["git", "status", "--porcelain"], cwd=ROOT, text=True).strip():
        raise ValueError("preserve a clean freeze before readiness")
    frozen_sources = sources()
    commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    free = spot()
    record = {"measured_utc": datetime.now(timezone.utc).isoformat(), "available_physical_bytes": free,
              "spot_floor_bytes": SPOT_FLOOR, "passed": free >= SPOT_FLOOR, "code_commit": commit}
    with spots_path.open("a", encoding="utf-8") as stream:
        stream.write(json.dumps(record, allow_nan=False) + "\n")
    if free < SPOT_FLOOR:
        print(json.dumps({"spot_withheld": record, "window_consumed": False}, indent=2), flush=True)
        return 79
    started = time.monotonic()
    native_status = check_headroom.check(window_path)
    window = json.loads(window_path.read_bytes())
    receipt = {
        "scope": "one explicitly permitted additional mapped-engineering readiness window; no study-call authority or automatic retry",
        "code_commit": commit, "sources_sha256": frozen_sources,
        "spot": record, "spots_path": str(spots_path),
        "window_path": str(window_path), "window_sha256": sha(window_path),
        "readiness_native_status": native_status, "model_launched": False,
        "created_utc": datetime.now(timezone.utc).isoformat(),
    }
    save(receipt_path, receipt, initial=True)
    if native_status != 0 or window.get("ready") is not True:
        return native_status if native_status != 0 else 78
    if (window["threshold_bytes"] != 6 * 1024 ** 3 or window["complete_window"] is not True
            or len(window["samples"]) != 61 or window["minimum_free_bytes"] < window["threshold_bytes"]):
        raise ValueError("readiness receipt does not meet mapped engineering policy")
    if sources() != frozen_sources or subprocess.check_output(["git", "status", "--porcelain"], cwd=ROOT, text=True).strip():
        raise ValueError("source changed during readiness")
    # The helper starts its own elapsed clock after entry. Using our earlier
    # call-start time therefore gives an upper bound on age of its last sample.
    delay_upper_bound = time.monotonic() - (started + window["samples"][-1]["elapsed_seconds"])
    receipt["launch_delay_upper_bound_seconds"] = delay_upper_bound
    if not 0 <= delay_upper_bound <= MAX_DELAY:
        receipt["launch_withheld_reason"] = "last readiness sample too old"
        save(receipt_path, receipt)
        return 78
    command = [sys.executable, str(CHILD), "--model-dir", "D:/ic-data/qwen-1.5b-instruct", "--output", str(output)]
    receipt["command"] = command
    receipt["launch_requested_utc"] = datetime.now(timezone.utc).isoformat()
    save(receipt_path, receipt)
    def before_spawn():
        # Runs after receipt writing AND launcher log opening. Only the
        # unavoidable scheduling gap remains between this clock and Popen.
        if sources() != frozen_sources or subprocess.check_output(["git", "status", "--porcelain"], cwd=ROOT, text=True).strip() or subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip() != commit:
            raise StaleReadiness("source or commit changed before spawn")
        age = time.monotonic() - (started + window["samples"][-1]["elapsed_seconds"])
        receipt["launch_delay_upper_bound_seconds"] = age
        receipt["pre_spawn_checked_utc"] = datetime.now(timezone.utc).isoformat()
        if not 0 <= age <= MAX_DELAY:
            raise StaleReadiness("last readiness sample too old")
        return {"window_sha256": receipt["window_sha256"],
                "launch_delay_upper_bound_seconds": age,
                "checked_utc": receipt["pre_spawn_checked_utc"]}

    try:
        terminal = launch(command, output, timeout=TIMEOUT, before_spawn=before_spawn)
    except StaleReadiness as error:
        receipt["launch_withheld_reason"] = str(error)
        save(receipt_path, receipt)
        return 78
    receipt["model_launched"] = True
    receipt["terminal"] = terminal
    save(receipt_path, receipt)
    print(json.dumps({"readiness_launch_receipt": str(receipt_path), "terminal": terminal}, indent=2), flush=True)
    return 76 if terminal["timed_out"] else terminal["exit_code"]


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: launch_mapped_cpu_v1_resource.py NEW_RESULT_DIRECTORY")
    raise SystemExit(main(Path(sys.argv[1])))
