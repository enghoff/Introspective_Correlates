"""Guarded launch of capability screen v1: readiness windows, receipts and one bounded child.

Policy (docs/capability-screen-v1.md): a single spot reading must reach SPOT_FLOOR before a window
is consumed; each window is the standard 61-sample check at 8.5 GiB; at most MAX_WINDOWS windows
may be consumed, each in its own orchestrator hold; a withheld window launches nothing. Once a
child is spawned, the attempt is used, whatever its outcome. The output and every record name
are fixed. The protocol must carry the exact frozen status line and the tree must be clean.
"""

from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "pilot/reference"), str(ROOT / "pilot/syntax"), str(ROOT / "pilot")]

import check_headroom
from launch import launch
from resources import ResourceGuard

PROTOCOL = ROOT / "docs/capability-screen-v1.md"
CHILD = ROOT / "pilot/screen/run_screen_v1.py"
ATTEMPT = Path("D:/ic-data/capability-screen-v1-qwen15")
PREFIX = "capability-screen-v1-"
TIMEOUT = 3660  # child's own guard stops at 3,600 s; this is the backstop
MAX_DELAY = 15
MAX_WINDOWS = 3
WINDOW_FLOOR = check_headroom.THRESHOLD
SPOT_FLOOR = 9 * 1024 ** 3
STATUS = re.compile(r"^\d{1,2} [A-Z][a-z]+ 2026\. \*\*Status: frozen before neural inference\.\*\*")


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
    lines = [line for line in Path(path).read_text(encoding="utf-8").splitlines() if line.strip()]
    return len(lines) > 1 and lines[0].startswith("# ") and STATUS.match(lines[1]) is not None


def sources():
    paths = [Path(__file__), ROOT / "pilot/reference/adjudicate_screen_v1.py", CHILD, PROTOCOL,
             ROOT / "pilot/reference/launch.py", ROOT / "pilot/syntax/check_headroom.py",
             ROOT / "pilot/resources.py", ROOT / "pilot/screen/screen_resources.py"]
    return {p.resolve().relative_to(ROOT).as_posix(): sha(p) for p in paths}


def spot():
    free, _rss, _private = ResourceGuard().measure()
    return free


def window_paths(output, n):
    return (output.with_name(f"{output.name}-window{n}-headroom.json"),
            output.with_name(f"{output.name}-window{n}-receipt.json"))


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, text=True).strip()


def main(output):
    if Path(output).resolve() != ATTEMPT.resolve():
        raise ValueError("this protocol permits only the named capability-screen output")
    output = ATTEMPT.resolve()
    log, exit_record = output.with_suffix(".log"), output.with_name(output.name + "-exit.json")
    if any(p.exists() for p in (output, log, exit_record)):
        raise ValueError("a child was already launched; preserve its records")
    used = [n for n in range(1, MAX_WINDOWS + 2) if any(p.exists() for p in window_paths(output, n))]
    if used != list(range(1, len(used) + 1)):
        raise ValueError("window records are not contiguous")
    for n in used:
        receipt_path = window_paths(output, n)[1]
        if not receipt_path.exists() or json.loads(receipt_path.read_bytes()).get("model_launched") is not False:
            raise ValueError("an earlier window is incomplete or launched; adjudicate before any new window")
    if len(used) >= MAX_WINDOWS:
        raise ValueError("readiness windows exhausted; reassess")
    if not output.parent.is_dir():
        raise ValueError("choose an existing local result parent")
    if not frozen(PROTOCOL):
        raise ValueError("protocol remains unfrozen")
    if git("status", "--porcelain"):
        raise ValueError("preserve a clean freeze before readiness")
    free = spot()
    if free < SPOT_FLOOR:
        print(json.dumps({"spot_withheld": {"available_physical_bytes": free, "spot_floor_bytes": SPOT_FLOOR},
                          "window_consumed": False}, indent=2), flush=True)
        return 79
    n = len(used) + 1
    window_path, receipt_path = window_paths(output, n)
    frozen_sources = sources()
    commit = git("rev-parse", "HEAD")
    started = time.monotonic()
    native_status = check_headroom.check(window_path)
    window = json.loads(window_path.read_bytes())
    receipt = {"scope": "capability screen v1 readiness window; no automatic retry", "window_index": n,
               "code_commit": commit, "sources_sha256": frozen_sources, "spot_available_bytes": free,
               "spot_floor_bytes": SPOT_FLOOR, "window_path": str(window_path), "window_sha256": sha(window_path),
               "readiness_native_status": native_status, "model_launched": False,
               "created_utc": datetime.now(timezone.utc).isoformat()}
    save(receipt_path, receipt, initial=True)
    if native_status != 0 or window.get("ready") is not True:
        return native_status if native_status != 0 else 78
    if (window["threshold_bytes"] != WINDOW_FLOOR or window["complete_window"] is not True
            or len(window["samples"]) != 61 or window["minimum_free_bytes"] < window["threshold_bytes"]):
        raise ValueError("readiness record does not meet policy")
    if sources() != frozen_sources or git("status", "--porcelain"):
        raise ValueError("source changed during readiness")
    command = [sys.executable, str(CHILD), "--model-dir", "D:/ic-data/qwen-1.5b-instruct", "--output", str(output)]
    receipt["command"] = command
    receipt["launch_requested_utc"] = datetime.now(timezone.utc).isoformat()
    save(receipt_path, receipt)

    def before_spawn():
        if sources() != frozen_sources or git("status", "--porcelain") or git("rev-parse", "HEAD") != commit:
            raise StaleReadiness("source or commit changed before spawn")
        age = time.monotonic() - (started + window["samples"][-1]["elapsed_seconds"])
        receipt["launch_delay_upper_bound_seconds"] = age
        receipt["pre_spawn_checked_utc"] = datetime.now(timezone.utc).isoformat()
        if not 0 <= age <= MAX_DELAY:
            raise StaleReadiness("last readiness sample too old")
        return {"window_sha256": receipt["window_sha256"], "launch_delay_upper_bound_seconds": age,
                "checked_utc": receipt["pre_spawn_checked_utc"]}

    try:
        terminal = launch(command, output, timeout=TIMEOUT, before_spawn=before_spawn)
    except StaleReadiness as error:
        receipt["launch_withheld_reason"] = str(error)
        save(receipt_path, receipt)
        if log.exists() and not exit_record.exists():
            log.rename(log.with_name(f"{output.name}-window{n}-withheld.log"))
        return 78
    receipt["model_launched"] = True
    receipt["terminal"] = terminal
    save(receipt_path, receipt)
    print(json.dumps({"receipt": str(receipt_path), "terminal": terminal}, indent=2), flush=True)
    return 76 if terminal["timed_out"] else terminal["exit_code"]


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: launch_screen_v1.py D:/ic-data/capability-screen-v1-qwen15")
    raise SystemExit(main(Path(sys.argv[1])))
