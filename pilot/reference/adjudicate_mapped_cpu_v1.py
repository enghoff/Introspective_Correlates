"""Mandatory joint child-artifact, readiness and external-terminal adjudication."""

import argparse
import json
import math
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT/"pilot/reference"),str(ROOT/"pilot/mapped")]
import launch_mapped_cpu_v1 as wrapper
import run_mapped_preflight_v1 as child


def receipts(output,digest,manifest):
    output=output.resolve()
    window_path=output.with_name(output.name+"-headroom.json")
    receipt_path=output.with_name(output.name+"-readiness-launch.json")
    terminal_path=output.with_name(output.name+"-exit.json")
    window=child.strict(window_path.read_text(encoding="utf-8"))
    receipt=child.strict(receipt_path.read_text(encoding="utf-8"))
    terminal=child.strict(terminal_path.read_text(encoding="utf-8"))
    if (receipt["model_launched"] is not True or type(receipt["readiness_native_status"]) is not int
            or receipt["readiness_native_status"]!=0 or receipt["code_commit"]!=manifest["git_commit"]
            or receipt["sources_sha256"]!=wrapper.sources()
            or Path(receipt["window_path"]).resolve()!=window_path or receipt["window_sha256"]!=child.sha(window_path)):
        raise ValueError("invalid readiness/launch identity")
    samples=window["samples"];floor=6*1024**3
    if (window["ready"] is not True or window["complete_window"] is not True
            or type(window["threshold_bytes"]) is not int or window["threshold_bytes"]!=floor or len(samples)!=61):
        raise ValueError("invalid complete readiness window")
    times=[s["elapsed_seconds"] for s in samples];free=[s["available_physical_bytes"] for s in samples]
    if (any(type(v) not in (int,float) or not math.isfinite(v) or v<0 for v in times)
            or any(type(v) is not int or v<floor for v in free)
            or times[-1]-times[0]<30 or any(not .45<=b-a<=.75 for a,b in zip(times,times[1:]))
            or window["minimum_free_bytes"]!=min(free) or window["maximum_free_bytes"]!=max(free)):
        raise ValueError("invalid readiness samples")
    expected_window_sources={p:child.sha(ROOT/p) for p in (
        "pilot/reference/check_mapped_headroom.py","pilot/resources.py","docs/mapped-cpu-preflight-v1.md")}
    if window["sources_sha256"]!=expected_window_sources:raise ValueError("changed readiness sources")
    command=[sys.executable,str(wrapper.CHILD),"--model-dir","D:/ic-data/qwen-1.5b-instruct","--output",str(output)]
    if (terminal["command"]!=command or receipt["command"]!=command
            or not child.exact(terminal,receipt["terminal"])
            or terminal["captured_manifest_sha256"]!=digest or terminal["launcher_sha256"]!=child.sha(ROOT/"pilot/reference/launch.py")
            or terminal["console_sha256"]!=child.sha(output.with_suffix(".log"))):
        raise ValueError("invalid external terminal binding")
    if (type(terminal["exit_code"]) is not int or terminal["exit_code"]!=0
            or terminal["timed_out"] is not False or terminal["child_reaped"] is not True
            or type(terminal["timeout_seconds"]) is not int or terminal["timeout_seconds"]!=120
            or type(terminal["pid"]) is not int or terminal["pid"]<=0
            or type(terminal["elapsed_seconds"]) not in (int,float)
            or not math.isfinite(terminal["elapsed_seconds"]) or not 0<=terminal["elapsed_seconds"]<120):
        raise ValueError("external exit/timeout/resource outcome closes preflight")
    pre=terminal["pre_spawn"];age=pre["launch_delay_upper_bound_seconds"]
    if (pre["window_sha256"]!=child.sha(window_path) or type(age) not in (int,float)
            or not math.isfinite(age) or not 0<=age<=15
            or not child.exact(age,receipt["launch_delay_upper_bound_seconds"]) or pre["checked_utc"]!=receipt["pre_spawn_checked_utc"]):
        raise ValueError("invalid immediate pre-spawn freshness")
    return {"readiness_samples":61,"readiness_floor_bytes":floor,"exit_code":0,"timed_out":False,
            "child_reaped":True,"elapsed_seconds":terminal["elapsed_seconds"],"launch_age_upper_bound_seconds":age,
            "external_records_sha256":{str(p):child.sha(p) for p in (window_path,receipt_path,terminal_path,output.with_suffix(".log"))}}


def adjudicate(output,digest,*,allow_fixture=False):
    result=child.audit(output,digest,allow_fixture=allow_fixture)
    manifest=child.strict((output/"manifest.json").read_text(encoding="utf-8"))
    external=receipts(output,digest,manifest)
    summary=child.strict((output/"summary.json").read_text(encoding="utf-8"))
    if summary["elapsed_seconds"]>external["elapsed_seconds"]+1e-6:
        raise ValueError("child elapsed exceeds enclosing external interval")
    return {**result,"external":external,"scope":"joint numerical/resource engineering outcome only; no scientific-run authority"}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--audit",required=True,type=Path);parser.add_argument("--manifest-sha256",required=True)
    args=parser.parse_args()
    print(json.dumps(adjudicate(args.audit,args.manifest_sha256),indent=2))


if __name__=="__main__":main()
