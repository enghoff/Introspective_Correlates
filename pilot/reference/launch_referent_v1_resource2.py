"""One owner-directed additional referent/payload readiness window and bounded launch.

Port of the reviewed launch_mapped_cpu_v1_resource.py design to the unchanged referent/payload
study: same spot gate, spot log, reservation and single-window rules, with the study's own
8.5 GiB readiness helper, 1800-second cap and child. Original mapped design notes: the output is fixed to ATTEMPT;
the resource supplement and base protocol must carry the exact frozen status line;
no other new mapped window may exist; a single same-measurement spot reading must reach
SPOT_FLOOR before any reserved file is written; every spot is appended to one log that
is capped, spaced and deadline-bounded, and a passing spot consumes the window even if
the window is later interrupted; the receipt binds the supplement, resource scripts and
the spot-log digest.
"""

from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "pilot/reference"), str(ROOT / "pilot/syntax"), str(ROOT / "pilot")]

import check_headroom
from launch import launch
from resources import ResourceGuard

PROTOCOL = ROOT / "docs/referent-payload-resource-disposition-v2.md"
PRIOR_SUPPLEMENT = ROOT / "docs/referent-payload-resource-disposition-v1.md"
BASE_PROTOCOL = ROOT / "docs/referent-payload-development-v1.md"
CHILD = ROOT / "pilot/referent/run_referent_v1.py"
TIMEOUT = 1800
MAX_DELAY = 15
WINDOW_FLOOR = int(8.5 * 1024 ** 3)
ATTEMPT = Path("D:/ic-data/referent-payload-v1-qwen15-resource2")
PREFIX = "referent-payload-v1-qwen15-"
PRIOR_WINDOWS = {"referent-payload-v1-qwen15-attempt1-headroom.json", "referent-payload-v1-qwen15-resource1-headroom.json"}
SPOT_FLOOR = 9 * 1024 ** 3
MAX_SPOTS = 8
MIN_SPACING_SECONDS = 300
DEADLINE_UTC = datetime(2026, 12, 1, 18, 30, tzinfo=timezone.utc)  # 2 December 00:00 IST
STATUS = "30 November 2026. **Status: frozen before neural inference.**"


class StaleReadiness(ValueError):
    pass


def sha(path):
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def save(path, value, *, initial=False):
    raw = (json.dumps(value, indent=2, allow_nan=False) + "\n").encode("utf-8")
    if initial:
        with path.open("xb") as stream:
            stream.write(raw)
    else:
        pending = path.with_suffix(".pending")
        with pending.open("xb") as stream:
            stream.write(raw)
        pending.replace(path)


def frozen(path):
    """The first paragraph after the title must open with the exact status line."""
    lines = [line for line in Path(path).read_text(encoding="utf-8").splitlines() if line.strip()]
    return len(lines) > 1 and lines[0].startswith("# ") and lines[1].startswith(STATUS)


def sources():
    paths = [Path(__file__), ROOT / "pilot/reference/adjudicate_referent_v1_resource2.py", CHILD, PROTOCOL,
             PRIOR_SUPPLEMENT, BASE_PROTOCOL, ROOT / "pilot/reference/launch.py",
             ROOT / "pilot/syntax/check_headroom.py", ROOT / "pilot/resources.py",
             ROOT / "pilot/referent/referent_resources.py"]
    return {p.resolve().relative_to(ROOT).as_posix(): sha(p) for p in paths}


def spot():
    free, _rss, _private = ResourceGuard().measure()
    return free


def read_spots(path):
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]


def other_windows(attempt):
    found = {p.name for p in attempt.parent.glob(PREFIX + "*-headroom.json")}
    return sorted(found - PRIOR_WINDOWS)


def main(output):
    output = output.resolve()
    if output != ATTEMPT.resolve():
        raise ValueError("this disposition permits only the named resource2 output")
    output = ATTEMPT.resolve()  # canonical spelling for the bound child command
    window_path = output.with_name(output.name + "-headroom.json")
    receipt_path = output.with_name(output.name + "-readiness-launch.json")
    spots_path = output.with_name(output.name + "-spots.jsonl")
    reservation_path = output.with_name(output.name + "-reservation.json")
    reserved = [output, window_path, receipt_path, reservation_path, output.with_suffix(".log"), output.with_name(output.name + "-exit.json")]
    if any(path.exists() for path in reserved):
        raise ValueError("preserve existing attempt/window/launch records")
    if other_windows(output):
        raise ValueError("another referent/payload readiness window already exists")
    if not output.parent.is_dir():
        raise ValueError("choose an existing local result parent")
    if not frozen(PROTOCOL) or not frozen(BASE_PROTOCOL):
        raise ValueError("referent resource supplement or base protocol remains unfrozen")
    if subprocess.check_output(["git", "status", "--porcelain"], cwd=ROOT, text=True).strip():
        raise ValueError("preserve a clean freeze before readiness")
    earlier = read_spots(spots_path)
    if any(record["passed"] is not False for record in earlier):
        raise ValueError("a passing spot already consumed the single window")
    if len(earlier) >= MAX_SPOTS:
        raise ValueError("spot attempts exhausted; reassess")
    now = datetime.now(timezone.utc)
    if now >= DEADLINE_UTC:
        raise ValueError("spot deadline passed; reassess")
    if earlier and (now - datetime.fromisoformat(earlier[-1]["measured_utc"])).total_seconds() < MIN_SPACING_SECONDS:
        raise ValueError("spot readings must be at least five minutes apart")
    frozen_sources = sources()
    commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    free = spot()
    measured = datetime.now(timezone.utc)
    record = {"index": len(earlier), "measured_utc": measured.isoformat(),
              "available_physical_bytes": free, "spot_floor_bytes": SPOT_FLOOR,
              "passed": free >= SPOT_FLOOR and measured < DEADLINE_UTC, "code_commit": commit}
    with spots_path.open("a", encoding="utf-8") as stream:
        stream.write(json.dumps(record, allow_nan=False) + "\n")
        stream.flush()
        os.fsync(stream.fileno())
    if not record["passed"]:
        print(json.dumps({"spot_withheld": record, "window_consumed": False}, indent=2), flush=True)
        return 79
    spots_sha256 = sha(spots_path)
    # A second reserved record of the passing spot: re-opening the instance would
    # require deleting both this file and the passing log line.
    save(reservation_path, {"spot": record, "spots_sha256": spots_sha256}, initial=True)
    started = time.monotonic()
    native_status = check_headroom.check(window_path)
    window = json.loads(window_path.read_bytes())
    receipt = {
        "scope": "one owner-directed additional referent/payload readiness window; unchanged scientific protocol; no automatic retry",
        "code_commit": commit, "sources_sha256": frozen_sources,
        "spot": record, "spots_path": str(spots_path), "spots_sha256": spots_sha256,
        "window_path": str(window_path), "window_sha256": sha(window_path),
        "readiness_native_status": native_status, "model_launched": False,
        "created_utc": datetime.now(timezone.utc).isoformat(),
    }
    save(receipt_path, receipt, initial=True)
    if native_status != 0 or window.get("ready") is not True:
        return native_status if native_status != 0 else 78
    if (window["threshold_bytes"] != WINDOW_FLOOR or window["complete_window"] is not True
            or len(window["samples"]) != 61 or window["minimum_free_bytes"] < window["threshold_bytes"]):
        raise ValueError("readiness receipt does not meet referent/payload policy")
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
        raise SystemExit("Usage: launch_referent_v1_resource2.py D:/ic-data/referent-payload-v1-qwen15-resource2")
    raise SystemExit(main(Path(sys.argv[1])))
