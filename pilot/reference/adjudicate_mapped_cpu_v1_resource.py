"""Mandatory joint adjudication for the additional-window mapped preflight.

Runs the unchanged reviewed adjudicator, substituting only the resource wrapper
whose source set and child command the receipt must match.
"""

import argparse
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


def adjudicate(output, digest, *, allow_fixture=False):
    if reviewed.wrapper is not resource_wrapper:
        raise RuntimeError("resource wrapper binding was replaced")
    result = reviewed.adjudicate(output, digest, allow_fixture=allow_fixture)
    output = output.resolve()
    receipt = child.strict(output.with_name(output.name + "-readiness-launch.json").read_text(encoding="utf-8"))
    spots_path = output.with_name(output.name + "-spots.jsonl")
    spots = [child.strict(line) for line in spots_path.read_text(encoding="utf-8").splitlines()]
    record = receipt["spot"]
    if (Path(receipt["spots_path"]).resolve() != spots_path or not spots or not child.exact(spots[-1], record)
            or record["passed"] is not True or type(record["available_physical_bytes"]) is not int
            or record["available_physical_bytes"] < resource_wrapper.SPOT_FLOOR
            or record["spot_floor_bytes"] != resource_wrapper.SPOT_FLOOR or record["code_commit"] != receipt["code_commit"]):
        raise ValueError("invalid spot precondition")
    return {**result, "spot_precondition": record, "spot_readings": len(spots),
            "resource_disposition": "docs/mapped-cpu-resource-disposition-v1.md"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--audit", required=True, type=Path)
    parser.add_argument("--manifest-sha256", required=True)
    args = parser.parse_args()
    print(json.dumps(adjudicate(args.audit, args.manifest_sha256), indent=2))


if __name__ == "__main__":
    main()
