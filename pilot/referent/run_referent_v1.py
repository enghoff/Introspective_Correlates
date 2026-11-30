"""Finite prospective referent/payload retention, execution and strict raw audit."""

import argparse
import hashlib
import json
import math
from pathlib import Path
import re
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
PILOT = HERE.parent
ROOT = PILOT.parent
sys.path[:0] = [str(HERE), str(PILOT / "syntax"), str(PILOT)]

from model_path import DegenerateFit, check_trace, fit, forward, reduce
from plan import MATERIAL, render
from preflight import preflight
from score import calibration, strict_loads, summarize

PROTOCOL = ROOT / "docs/referent-payload-development-v1.md"
SOURCES = tuple(sorted([p.relative_to(ROOT).as_posix() for p in HERE.glob("*.py")]
                       + ["pilot/syntax/checkpoints.py", "pilot/modeling.py", "pilot/resources.py", "pilot/run.py"]))
INPUTS = (MATERIAL.relative_to(ROOT).as_posix(), PROTOCOL.relative_to(ROOT).as_posix())
PROFILE = {"renderer": "raw_prefix_no_special_tokens", "system": None, "use_cache": False,
           "device": "cpu", "precision": "bfloat16", "attention": "eager", "threads": 4,
           "vocabulary_projection_precision": "bfloat16", "normalization_precision": "float64",
           "edit_block_input_zero_indexed": 14, "readout_block_input_zero_indexed": 24,
           "interchange": "exact_one_vector_BF16_copy", "generation": None, "seed": 1729,
           "deterministic_algorithms": True, "runtime_cap_seconds": 1800}
BOUNDARY_FIELDS = {"h14_boundary_before", "h14_wrong_before", "h14_boundary_after", "edit_before", "edit_after", "h24"}


def sha(path):
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream,"sha256").hexdigest()


def write_json(path,value):
    with Path(path).open("xb") as stream:
        stream.write((json.dumps(value,indent=2,allow_nan=False)+"\n").encode())


def exact(left,right):
    return json.dumps(left,sort_keys=True,allow_nan=False) == json.dumps(right,sort_keys=True,allow_nan=False)


def save_tensors(path,tensors):
    from safetensors.torch import save_file
    path = Path(path)
    pending = path.with_suffix(".pending")
    if path.exists() or pending.exists():
        raise ValueError("refuse retained tensor replacement")
    path.parent.mkdir(parents=True,exist_ok=True)
    save_file(tensors,str(pending))
    pending.replace(path)


def file_inventory(output):
    return {p.relative_to(output).as_posix():sha(p) for p in sorted(output.rglob("*"))
            if p.is_file() and p != output/"manifest.json"}


def raw_equal(left,right,fields=None):
    import torch
    keys = set(left) if fields is None else fields
    return (set(left) == set(right) if fields is None else keys <= set(left) and keys <= set(right)) and all(torch.equal(left[k],right[k]) for k in keys)


def raw_controls(ledger,observed,*,calibration_only=False):
    calls = [c for c in ledger["calls"] if c["id"] in observed]
    by_row = {c["row_id"]:observed[c["id"]] for c in calls if c["suffix"] is None}
    branches,clean,sham = {},{},{}
    counts = {"sham_exact":0,"repeat_exact":0,"branch_exact":0,"prefix_exact":0,"host_origin_exact":0}
    for c in calls:
        if c["phase"] == "evaluation_diagnostic" or c["repeat_of"]:
            if not raw_equal(observed[c["id"]],by_row[c["row_id"]],{"h14_boundary_before","h14_wrong_before"}):
                raise ValueError("intervention before-state differs from stored host prefix")
            counts["host_origin_exact"] += 1
        if c["repeat_of"]:
            if not raw_equal(observed[c["id"]],observed[c["repeat_of"]]):
                raise ValueError("raw repeat differs")
            counts["repeat_exact"] += 1
        elif c["suffix"] is not None:
            key = (c["row_id"],c["arm"],c["source_id"])
            branches.setdefault(key,{})[c["suffix"]] = observed[c["id"]]
            if c["cell_id"] is None and c["arm"] == "clean":
                clean[c["row_id"],c["suffix"]] = observed[c["id"]]
            elif c["arm"] == "sham":
                sham[c["row_id"],c["suffix"]] = observed[c["id"]]
    for (row_id,arm,_source),pair in branches.items():
        if set(pair) != {0,1} or not raw_equal(pair[0],pair[1],BOUNDARY_FIELDS):
            raise ValueError("diagnostic branch changed stored boundary")
        counts["branch_exact"] += 1
        if arm == "clean":
            if not raw_equal(pair[0],by_row[row_id],BOUNDARY_FIELDS):
                raise ValueError("diagnostic changed prefix-only observation")
            counts["prefix_exact"] += 1
    for key,value in sham.items():
        if not raw_equal(value,clean[key]):
            raise ValueError("actual sham differs from clean")
        counts["sham_exact"] += 1
    expected = {"sham_exact":0,"repeat_exact":0,"branch_exact":32,"prefix_exact":32,"host_origin_exact":0} if calibration_only else {
        "sham_exact":32,"repeat_exact":4,"branch_exact":320,"prefix_exact":48,"host_origin_exact":580}
    if counts != expected:
        raise ValueError("incomplete computational control inventory")
    return counts


def finish(output,manifest,summary,measured=None):
    if measured is not None:
        write_json(output/"derived.json",measured)
    write_json(output/"summary.json",summary)
    manifest["files"] = file_inventory(output)
    temporary = output/"manifest.completed.pending"
    write_json(temporary,manifest)
    temporary.replace(output/"manifest.json")
    print(json.dumps({"manifest_sha256":sha(output/"manifest.json"),"status":summary["status"],
                      "actual_calls":summary["actual_calls"],"decision":summary.get("decision",summary.get("result",{}).get("decision"))},indent=2),flush=True)


def run(model_dir,output):
    if "Status: frozen before neural inference." not in PROTOCOL.read_text(encoding="utf-8"):
        raise ValueError("prospective draft is not frozen for inference")
    if output.exists():
        raise ValueError("preserve existing output")
    if subprocess.check_output(["git","status","--porcelain"],cwd=ROOT,text=True).strip():
        raise ValueError("clean prospective freeze required")
    from referent_resources import limit_threads,start_guard
    limit_threads()
    guard = start_guard()
    import torch
    from checkpoints import build_signature,make_reader
    torch.set_num_threads(4)
    torch.manual_seed(1729)
    torch.use_deterministic_algorithms(True)
    ledger,encoded = render(),preflight(model_dir)
    layouts = encoded["layouts"]
    signature = build_signature(model_dir,"qwen15")
    kind = signature.pop("evidence_kind","language_model_run")
    signature.update(PROFILE)
    signature["executable_sources_sha256"] = {p:sha(ROOT/p) for p in SOURCES}
    signature["input_sources_sha256"] = {p:sha(ROOT/p) for p in INPUTS}
    signature["planned_ledger_sha256"] = hashlib.sha256(json.dumps(ledger,sort_keys=True).encode()).hexdigest()
    manifest = {"schema":"referent-payload-manifest-v1","signature":signature,"model_dir":str(model_dir),
                "git_commit":subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip(),
                "working_tree_dirty":False,"evidence_kind":kind}
    output.mkdir(parents=True)
    for relative in (*SOURCES,*INPUTS):
        path = output/"source-snapshot"/relative
        path.parent.mkdir(parents=True,exist_ok=True)
        path.write_bytes((ROOT/relative).read_bytes())
    write_json(output/"manifest.json",manifest)
    write_json(output/"ledger.json",ledger)
    write_json(output/"encoded-plan.json",encoded)
    reader = make_reader(model_dir,"qwen15")
    observed,prefix_raw,measured = {},{},{}
    fitted = None
    started = time.monotonic()
    for index,c in enumerate(ledger["calls"]):
        source = None if c["source_id"] is None else prefix_raw[c["source_id"]]["h14_boundary_before"]
        raw,trace = forward(reader,layouts[c["row_id"]],c["arm"],source,c["suffix"])
        relative = f"raw/{index:04d}.safetensors"
        save_tensors(output/relative,raw)
        record = {"call":c,"raw_path":relative,"raw_sha256":sha(output/relative),"trace":trace}
        with (output/"events.jsonl").open("a",encoding="utf-8",newline="\n") as stream:
            stream.write(json.dumps(record,allow_nan=False)+"\n")
        check_trace(raw,trace,layouts[c["row_id"]],c["arm"],source)
        observed[c["id"]] = raw
        if c["suffix"] is None:
            prefix_raw[c["row_id"]] = raw
        if index == 31:
            try:
                fitted = fit(ledger,prefix_raw)
            except DegenerateFit as error:
                finish(output,manifest,{"status":"degenerate_instrument","reason":str(error),"actual_calls":32,
                       "maximum_calls":788,"decision":"close_unqualified_instrument",
                       "elapsed_scoring_seconds":time.monotonic()-started,"resources":guard.read()})
                return
            save_tensors(output/"fitted.safetensors",fitted)
            for old in ledger["calls"][:32]:
                measured[old["id"]] = reduce(observed[old["id"]],encoded["target_ids"],fitted)
        elif fitted is not None:
            measured[c["id"]] = reduce(raw,encoded["target_ids"],fitted)
        if index == 127:
            raw_controls(ledger,observed,calibration_only=True)
            cal = calibration(ledger,measured)
            if not cal["passes"]:
                finish(output,manifest,{"status":"calibration_failed","actual_calls":128,"maximum_calls":788,
                       "decision":"close_unqualified_instrument","calibration":cal,
                       "elapsed_scoring_seconds":time.monotonic()-started,"resources":guard.read()},measured)
                return
        if c["repeat_of"] and not raw_equal(raw,observed[c["repeat_of"]]):
            raise ValueError("raw repeat differs")
        guard.check()
        if (index+1)%32 == 0:
            print(json.dumps({"completed_calls":index+1,"maximum_calls":788}),flush=True)
    controls = raw_controls(ledger,observed)
    finish(output,manifest,{"status":"completed","actual_calls":788,"maximum_calls":788,
           "result":summarize(ledger,measured,controls),"elapsed_scoring_seconds":time.monotonic()-started,
           "resources":guard.read()},measured)


def audit(output,trusted_digest,*,allow_fixture=False):
    import torch
    from safetensors.torch import load as load_bytes
    if sha(output/"manifest.json") != trusted_digest:
        raise ValueError("changed independently trusted manifest")
    manifest = strict_loads((output/"manifest.json").read_text(encoding="utf-8"))
    if manifest["schema"] != "referent-payload-manifest-v1":
        raise ValueError("wrong manifest schema")
    kind = manifest["evidence_kind"]
    if kind not in ("language_model_run","software_fixture") or kind == "software_fixture" and not allow_fixture:
        raise ValueError("software fixtures are not language-model evidence")
    signature = manifest["signature"]
    from checkpoints import SPECS
    from run import MODEL_FILES
    spec = SPECS["qwen15"]
    if (signature["model"] != spec["model"] or signature["revision"] != spec["revision"]
            or set(signature["model_files_sha256"]) != set(MODEL_FILES)
            or signature["model_files_sha256"]["model.safetensors"] != spec["weights"]):
        raise ValueError("changed pinned model identity")
    if not exact({k:signature[k] for k in PROFILE},PROFILE):
        raise ValueError("changed execution profile")
    torch.set_num_threads(4)
    torch.use_deterministic_algorithms(True)
    if type(manifest.get("git_commit")) is not str or re.fullmatch("[0-9a-f]{40}",manifest["git_commit"]) is None:
        raise ValueError("invalid full git commit")
    if manifest.get("working_tree_dirty") is not False:
        raise ValueError("run was not recorded clean")
    if set(signature["executable_sources_sha256"]) != set(SOURCES) or set(signature["input_sources_sha256"]) != set(INPUTS):
        raise ValueError("changed source inventory")
    for relative,digest in {**signature["executable_sources_sha256"],**signature["input_sources_sha256"]}.items():
        if sha(ROOT/relative) != digest or sha(output/"source-snapshot"/relative) != digest:
            raise ValueError("changed live or archived source/input")
    for name,digest in signature["model_files_sha256"].items():
        if sha(Path(manifest["model_dir"])/name) != digest:
            raise ValueError("changed pinned model asset")
    if not exact(file_inventory(output),manifest["files"]):
        raise ValueError("incomplete/unlisted/changed artifacts")
    ledger = render()
    if (not exact(ledger,strict_loads((output/"ledger.json").read_text(encoding="utf-8")))
            or hashlib.sha256(json.dumps(ledger,sort_keys=True).encode()).hexdigest() != signature["planned_ledger_sha256"]):
        raise ValueError("changed prospective plan")
    encoded = preflight(Path(manifest["model_dir"]))
    if not exact(encoded,strict_loads((output/"encoded-plan.json").read_text(encoding="utf-8"))):
        raise ValueError("changed real tokenizer layout")
    summary = strict_loads((output/"summary.json").read_text(encoding="utf-8"))
    elapsed = summary.get("elapsed_scoring_seconds")
    if type(elapsed) not in (int,float) or not math.isfinite(elapsed) or not 0 <= elapsed < 1800:
        raise ValueError("invalid scoring elapsed time")
    resources = summary.get("resources")
    if kind == "software_fixture":
        if not exact(resources,{"software_fixture_no_resource_measurement":True}):
            raise ValueError("invalid explicit fixture resource metadata")
    elif (type(resources) is not dict or set(resources) != {"minimum_windows_free_bytes","maximum_working_set_bytes","maximum_private_bytes"}
          or any(type(v) is not int or v <= 0 for v in resources.values())
          or resources["minimum_windows_free_bytes"] < 4*1024**3
          or max(resources["maximum_working_set_bytes"],resources["maximum_private_bytes"]) >= 6*1024**3):
        raise ValueError("invalid or out-of-guard real-run resources")
    count = {"degenerate_instrument":32,"calibration_failed":128,"completed":788}.get(summary["status"])
    if (count is None or type(summary["actual_calls"]) is not int or summary["actual_calls"] != count
            or type(summary["maximum_calls"]) is not int or summary["maximum_calls"] != 788):
        raise ValueError("invalid terminal count")
    expected_files = {"ledger.json","encoded-plan.json","events.jsonl","summary.json"}
    expected_files.update("source-snapshot/"+p for p in (*SOURCES,*INPUTS))
    expected_files.update(f"raw/{i:04d}.safetensors" for i in range(count))
    if count > 32:
        expected_files.update(("fitted.safetensors","derived.json"))
    if set(manifest["files"]) != expected_files:
        raise ValueError("wrong terminal artifact inventory")
    records = [strict_loads(line) for line in (output/"events.jsonl").read_text(encoding="utf-8").splitlines()]
    if len(records) != count:
        raise ValueError("incorrect event count")
    observed,prefix_raw,measured = {},{},{}
    fitted = None
    for index,record in enumerate(records):
        c = ledger["calls"][index]
        relative = f"raw/{index:04d}.safetensors"
        if (set(record) != {"call","raw_path","raw_sha256","trace"} or not exact(record["call"],c)
                or record["raw_path"] != relative or record["raw_sha256"] != sha(output/relative)):
            raise ValueError("changed call/raw descriptor")
        raw = load_bytes((output/relative).read_bytes())
        source = None if c["source_id"] is None else prefix_raw[c["source_id"]]["h14_boundary_before"]
        check_trace(raw,record["trace"],encoded["layouts"][c["row_id"]],c["arm"],source)
        observed[c["id"]] = raw
        if c["suffix"] is None:
            prefix_raw[c["row_id"]] = raw
        if index == 31:
            try:
                fitted = fit(ledger,prefix_raw)
            except DegenerateFit as error:
                if count != 32 or summary.get("reason") != str(error) or summary.get("decision") != "close_unqualified_instrument":
                    raise ValueError("inconsistent degenerate outcome") from error
                return {"status":summary["status"],"calls":count,"manifest_sha256":trusted_digest,"evidence_kind":kind}
            if count == 32:
                raise ValueError("spurious degenerate outcome")
            if not raw_equal(fitted,load_bytes((output/"fitted.safetensors").read_bytes())):
                raise ValueError("fixed readout differs from raw fitting means")
            for old in ledger["calls"][:32]:
                measured[old["id"]] = reduce(observed[old["id"]],encoded["target_ids"],fitted)
        elif fitted is not None:
            measured[c["id"]] = reduce(raw,encoded["target_ids"],fitted)
    if not exact(measured,strict_loads((output/"derived.json").read_text(encoding="utf-8"))):
        raise ValueError("derived metrics differ from raw reconstruction")
    cal = calibration(ledger,measured)
    if count == 128:
        raw_controls(ledger,observed,calibration_only=True)
        if cal["passes"] or not exact(cal,summary["calibration"]) or summary.get("decision") != "close_unqualified_instrument":
            raise ValueError("inconsistent calibration closure")
    elif not exact(summarize(ledger,measured,raw_controls(ledger,observed)),summary["result"]):
        raise ValueError("changed complete scientific decision")
    return {"status":summary["status"],"calls":count,"manifest_sha256":trusted_digest,"evidence_kind":kind}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model-dir",type=Path,default=Path("D:/ic-data/qwen-1.5b-instruct"))
    parser.add_argument("--output",type=Path)
    parser.add_argument("--audit",type=Path)
    parser.add_argument("--manifest-sha256")
    args = parser.parse_args()
    if args.audit:
        if not args.manifest_sha256:
            parser.error("independently captured manifest SHA256 required")
        print(json.dumps(audit(args.audit,args.manifest_sha256),indent=2))
    else:
        if args.output is None:
            parser.error("--output required")
        run(args.model_dir,args.output)


if __name__ == "__main__":
    main()
