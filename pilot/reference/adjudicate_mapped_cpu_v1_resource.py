"""Mandatory joint adjudication for the additional-window mapped preflight.

Runs the unchanged reviewed adjudicator, substituting only the resource wrapper whose
source set and child command the receipt must match, then checks the named output and
the complete spot log. Importing this module rebinds the reviewed adjudicator's wrapper
in-process; never import both adjudicators into one process.
"""

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "pilot/reference"), str(ROOT / "pilot/mapped")]
import adjudicate_mapped_cpu_v1 as reviewed
import launch_mapped_cpu_v1_resource as resource_wrapper

reviewed.wrapper = resource_wrapper
child = reviewed.child
wrapper = resource_wrapper
EARLIEST_UTC = datetime(2026, 11, 30, 14, 0, tzinfo=timezone.utc)  # 19:30 IST, before any freeze
ATTEMPT1_FILES = {"mapped-cpu-preflight-v1-attempt1-headroom.json", "mapped-cpu-preflight-v1-attempt1-readiness-launch.json"}


def siblings(output):
    """No mapped attempt other than attempt1's two withheld files and attempt2's own records."""
    own = output.name
    extra = sorted(p.name for p in output.parent.glob("mapped-cpu-preflight-v1-attempt*")
                   if p.name not in ATTEMPT1_FILES and not (p.name == own or p.name.startswith(own + "-") or p.name.startswith(own + ".")))
    if extra:
        raise ValueError(f"other mapped attempt records exist: {extra}")
    return sorted(p.name for p in output.parent.glob("mapped-cpu-preflight-v1-attempt*"))


def spot_log(output, receipt, window):
    spots_path = output.with_name(output.name + "-spots.jsonl")
    if Path(receipt["spots_path"]).resolve() != spots_path or child.sha(spots_path) != receipt["spots_sha256"]:
        raise ValueError("spot log changed after the window started")
    spots = [child.strict(line) for line in spots_path.read_text(encoding="utf-8").splitlines()]
    if not spots or len(spots) > resource_wrapper.MAX_SPOTS:
        raise ValueError("spot count outside disposition")
    times = [datetime.fromisoformat(s["measured_utc"]) for s in spots]
    if (any(s["index"] != i for i, s in enumerate(spots))
            or any((b - a).total_seconds() < resource_wrapper.MIN_SPACING_SECONDS for a, b in zip(times, times[1:]))
            or times[0] < EARLIEST_UTC or times[-1] >= resource_wrapper.DEADLINE_UTC
            or any(s["spot_floor_bytes"] != resource_wrapper.SPOT_FLOOR or s["code_commit"] != receipt["code_commit"] for s in spots)):
        raise ValueError("spot sequence violates index, spacing, deadline, floor or commit")
    passed = [s for s in spots if s["passed"] is not False]
    record = receipt["spot"]
    if (len(passed) != 1 or passed[0] is not spots[-1] or not child.exact(spots[-1], record)
            or record["passed"] is not True or type(record["available_physical_bytes"]) is not int
            or record["available_physical_bytes"] < resource_wrapper.SPOT_FLOOR
            or record["spot_floor_bytes"] != resource_wrapper.SPOT_FLOOR or record["code_commit"] != receipt["code_commit"]
            or any(type(s["available_physical_bytes"]) is not int or s["available_physical_bytes"] >= resource_wrapper.SPOT_FLOOR for s in spots[:-1])):
        raise ValueError("invalid spot precondition")
    reservation_path = output.with_name(output.name + "-reservation.json")
    if not child.exact(child.strict(reservation_path.read_text(encoding="utf-8")),
                       {"spot": record, "spots_sha256": receipt["spots_sha256"]}):
        raise ValueError("reservation does not match the passing spot")
    gap = (datetime.fromisoformat(window["started_utc"]) - times[-1]).total_seconds()
    if not 0 <= gap <= 60:
        raise ValueError("passing spot does not immediately precede the window")
    return {"spot_precondition": record, "spot_readings": len(spots), "failed_spots": len(spots) - 1,
            "spot_to_window_seconds": gap, "spot_commits": sorted({s["code_commit"] for s in spots}),
            "spots_sha256": receipt["spots_sha256"], "reservation_sha256": child.sha(reservation_path)}


def adjudicate(output, digest, *, allow_fixture=False):
    if reviewed.wrapper is not resource_wrapper:
        raise RuntimeError("resource wrapper binding was replaced")
    output = Path(output)
    if output.resolve() != resource_wrapper.ATTEMPT.resolve():
        raise ValueError("this disposition permits only the named attempt2 output")
    result = reviewed.adjudicate(output, digest, allow_fixture=allow_fixture)
    resolved = output.resolve()
    try:
        receipt = child.strict(resolved.with_name(resolved.name + "-readiness-launch.json").read_text(encoding="utf-8"))
        window = child.strict(resolved.with_name(resolved.name + "-headroom.json").read_text(encoding="utf-8"))
        spots = spot_log(resolved, receipt, window)
        inventory = siblings(resolved)
    except (KeyError, TypeError, IndexError, FileNotFoundError) as error:
        raise ValueError(f"malformed spot evidence: {error!r}") from error
    return {**result, **spots, "attempt_inventory": inventory, "resource_disposition": "docs/mapped-cpu-resource-disposition-v1.md"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--audit", required=True, type=Path)
    parser.add_argument("--manifest-sha256", required=True)
    args = parser.parse_args()
    print(json.dumps(adjudicate(args.audit, args.manifest_sha256), indent=2))


if __name__ == "__main__":
    main()
