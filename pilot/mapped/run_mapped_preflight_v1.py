"""Three fixed nonscientific mapped-CPU forwards and retained engineering audit."""

from contextlib import ExitStack
import argparse
import hashlib
from importlib import metadata
import json
import math
from pathlib import Path
import platform
import re
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
PILOT = HERE.parent
ROOT = PILOT.parent
sys.path[:0] = [str(HERE),str(PILOT)]
from loader import header,make_reader
from mapped_resources import limit_threads,start_guard

PROTOCOL = ROOT/"docs/mapped-cpu-preflight-v1.md"
BASELINE = Path("D:/ic-data/cache-scoring-preflight-v1")
BASE_DIGEST = "99970842d7f48029e52f54ef8f120a0151b6d82400cac5b11131ca73128f201a"
BASE_RAW = "76c5e468ea2490f66b8b6d35737e7fdab650f80298e85326fd982b65cd4f9d9c"
BASE_INPUT = "46e795a58170a5fc440a13c807c4bbe45708ddbfffd4c6b41a948c18a9a6be6b"
IDS = [785,3054,374,11340,13,362,3241,374,1787,13]
LEDGER = [IDS,(IDS*3)[:29],(IDS*3)[:29]]
SOURCES = tuple(sorted([p.relative_to(ROOT).as_posix() for p in HERE.glob("*.py")]+["pilot/resources.py"]))
PROFILE = {"device":"cpu","precision":"bfloat16","attention":"eager","threads":4,"seed":1729,
           "batch_size":1,"use_cache":False,"generation":None,"system":None,"chat_template":None,
           "loading":"read_only_mmap_meta_assign","trim":"owned_process_after_each_decoder_and_lm_head",
           "maximum_forwards":3,"external_cap_seconds":120,"private_working_cap_bytes":int(2.5*1024**3),
           "system_free_floor_bytes":4*1024**3}
KIND = "nonscientific_installed_model_engineering"


def sha(path):
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream,"sha256").hexdigest()


def exact(a,b):
    return json.dumps(a,sort_keys=True,allow_nan=False)==json.dumps(b,sort_keys=True,allow_nan=False)


def write_json(path,value):
    with Path(path).open("xb") as stream:
        stream.write((json.dumps(value,indent=2,allow_nan=False)+"\n").encode())


def strict(text):
    def pairs(items):
        out={}
        for k,v in items:
            if k in out:raise ValueError("duplicate JSON key")
            out[k]=v
        return out
    def bad(value):raise ValueError("nonfinite JSON")
    return json.loads(text,object_pairs_hook=pairs,parse_constant=bad)


def inventory(output):
    return {p.relative_to(output).as_posix():sha(p) for p in sorted(output.rglob("*")) if p.is_file() and p != output/"manifest.json"}


def observe(reader,ids):
    import torch
    raw={};trace={"14":0,"24":0}
    def first(_module,args):
        trace["14"]+=1
        raw["h14"]=args[0][0,-1].detach().cpu().clone().contiguous()
    def second(_module,args):
        trace["24"]+=1
        raw["h24"]=args[0][0,-1].detach().cpu().clone().contiguous()
    with torch.inference_mode(),ExitStack() as stack:
        stack.enter_context(reader.model.model.layers[14].register_forward_pre_hook(first))
        stack.enter_context(reader.model.model.layers[24].register_forward_pre_hook(second))
        raw["logits"]=reader.model(input_ids=torch.tensor([ids],dtype=torch.long),use_cache=False).logits[0].detach().cpu().clone().contiguous()
    return raw,trace


def check_raw(raw,trace,length):
    import torch
    if set(trace)!={"14","24"} or any(type(v) is not int or v!=1 for v in trace.values()):
        raise ValueError("wrong capture count")
    if set(raw)!={"h14","h24","logits"}:
        raise ValueError("wrong retained raw keys")
    for k,t in raw.items():
        shape=(length,151936) if k=="logits" else (1536,)
        if t.dtype!=torch.bfloat16 or tuple(t.shape)!=shape or not torch.isfinite(t).all():
            raise ValueError("invalid retained raw tensor")


def check_baseline():
    if sha(BASELINE/"manifest.json")!=BASE_DIGEST or sha(BASELINE/"0-full.safetensors")!=BASE_RAW or sha(BASELINE/"encoded-inputs.json")!=BASE_INPUT:
        raise ValueError("historical numerical reference changed")
    if strict((BASELINE/"encoded-inputs.json").read_text(encoding="utf-8"))[0]["ids"]!=IDS:
        raise ValueError("reference IDs differ")
    baseline=strict((BASELINE/"manifest.json").read_text(encoding="utf-8"))
    signature=baseline["signature"]
    if (signature["revision"]!="989aa7980e4cf806f80c7fef2b1adb7bc71aa306"
            or any(signature[k]!=v for k,v in {"device":"cpu","precision":"bfloat16","threads":4,
                                               "seed":1729,"attention":"eager","batch_size":1}.items())):
        raise ValueError("reference model revision differs")
    return signature["model_files_sha256"]


def check_runtime(packages,python):
    expected={"torch":"2.6.0+cpu","transformers":"4.51.3","tokenizers":"0.21.1",
              "safetensors":"0.5.3","huggingface-hub":"0.30.2","numpy":"2.5.5"}
    if (not python.startswith("3.12.10 ") or any(packages.get(k)!=v for k,v in expected.items())):
        raise ValueError("pinned engineering runtime differs")


def decide(raws,records,setup):
    import torch
    from safetensors.torch import load as load_bytes
    reference=load_bytes((BASELINE/"0-full.safetensors").read_bytes())["logits"]
    baseline_delta=float((raws[0]["logits"].float()-reference.float()).abs().max())
    baseline_exact=torch.equal(raws[0]["logits"],reference)
    repeat_exact=all(torch.equal(raws[1][k],raws[2][k]) for k in raws[1])
    repeat_delta=max(float((raws[1][k].float()-raws[2][k].float()).abs().max()) for k in raws[1])
    estimate=setup+788*(max(records[1]["forward_seconds"],records[2]["forward_seconds"])+.10)+60
    return {"baseline_full_matrix_exact":baseline_exact,"baseline_max_abs_logit_delta":baseline_delta,
            "repeat_full_raw_exact":repeat_exact,"repeat_max_abs_raw_delta":repeat_delta,
            "projected_788_call_seconds":estimate,"planning_limit_seconds":1500,
            "decision":"consider_separate_execution_amendment" if baseline_exact and repeat_exact and estimate<=1500 else "close_mapped_execution_instance"}


def check_times(summary,records):
    values=[summary[k] for k in ("elapsed_seconds","setup_seconds","trim_seconds")]
    forwards=[r["forward_seconds"] for r in records]
    if any(type(v) not in (int,float) or not math.isfinite(v) or not 0<=v<120 for v in values+forwards):
        raise ValueError("invalid timing")
    elapsed,setup,trim=values
    active=math.fsum([setup,*forwards])
    # Only addition/subtraction roundoff in nested clock intervals is allowed;
    # one microsecond is not a parity or planning tolerance.
    slack=1e-6
    if (setup>elapsed+slack or any(v>elapsed+slack for v in forwards)
            or active>elapsed+slack or trim>elapsed+slack or trim>active+slack):
        raise ValueError("inconsistent timing intervals")


def run(model_dir,output):
    if "Status: frozen before installed-model inference." not in PROTOCOL.read_text(encoding="utf-8"):
        raise ValueError("engineering preflight is not frozen")
    if output.exists() or subprocess.check_output(["git","status","--porcelain"],cwd=ROOT,text=True).strip():
        raise ValueError("new output and clean freeze required")
    limit_threads();guard=start_guard();started=time.monotonic()
    import torch
    from safetensors.torch import save_file
    torch.set_num_threads(4);torch.manual_seed(1729);torch.use_deterministic_algorithms(True)
    packages={p.metadata["Name"]:p.version for p in metadata.distributions()}
    check_runtime(packages,sys.version)
    model_files=check_baseline()
    for name,digest in model_files.items():
        if sha(model_dir/name)!=digest:raise ValueError("current asset differs from historical reference")
    layout=header(model_dir/"model.safetensors")
    manifest={"schema":"mapped-cpu-preflight-manifest-v1","evidence_kind":KIND,
              "profile":PROFILE,"model_dir":str(model_dir),"model_files_sha256":model_files,
              "model":"Qwen/Qwen2.5-1.5B-Instruct","revision":"989aa7980e4cf806f80c7fef2b1adb7bc71aa306",
              "git_commit":subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip(),
              "working_tree_dirty":False,"python":sys.version,"platform":platform.platform(),
              "weight_header_sha256":hashlib.sha256(layout["header_bytes"]).hexdigest(),
              "packages":packages,
              "source_sha256":{p:sha(ROOT/p) for p in (*SOURCES,PROTOCOL.relative_to(ROOT).as_posix())}}
    output.mkdir(parents=True)
    for rel in manifest["source_sha256"]:
        dest=output/"source-snapshot"/rel;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes((ROOT/rel).read_bytes())
    write_json(output/"manifest.json",manifest);write_json(output/"ledger.json",LEDGER)
    reader=make_reader(model_dir)
    setup=time.monotonic()-started
    storage_before=reader.check_storage();raws=[];records=[]
    for i,ids in enumerate(LEDGER):
        before=dict(reader.trimmer.counts);start=time.monotonic()
        raw,trace=observe(reader,ids)
        elapsed=time.monotonic()-start
        path=output/f"raw/{i}.safetensors";path.parent.mkdir(exist_ok=True)
        save_file(raw,str(path))
        record={"index":i,"input_ids":ids,"trace":trace,"forward_seconds":elapsed,
                "trim_counts_before":before,"trim_counts_after":dict(reader.trimmer.counts),
                "raw_path":path.relative_to(output).as_posix(),"raw_sha256":sha(path)}
        with (output/"events.jsonl").open("a",encoding="utf-8",newline="\n") as stream:stream.write(json.dumps(record)+"\n")
        check_raw(raw,trace,len(ids));raws.append(raw);records.append(record);guard.check()
    storage_after=reader.check_storage()
    if not exact(storage_before,storage_after):raise ValueError("parameter storage changed")
    expected={"constructed":1,**{f"layer:{i}":3 for i in range(28)},"lm_head":3}
    if reader.trimmer.counts!=expected:raise ValueError("unexpected trim count")
    if sha(model_dir/"model.safetensors")!=model_files["model.safetensors"]:raise ValueError("weight file changed")
    summary={"status":"completed","actual_calls":3,"maximum_calls":3,"setup_seconds":setup,
             "storage_before":storage_before,"storage_after":storage_after,"trim_counts":expected,
             "trim_seconds":reader.trimmer.elapsed_seconds,"resources":guard.read(),"result":decide(raws,records,setup),
             "elapsed_seconds":time.monotonic()-started}
    check_times(summary,records)
    write_json(output/"summary.json",summary)
    if sum(p.stat().st_size for p in output.rglob("*") if p.is_file())>64*1024**2:
        raise ValueError("engineering artifact reserve exceeded")
    manifest["files"]=inventory(output);pending=output/"manifest.completed.pending";write_json(pending,manifest);pending.replace(output/"manifest.json")
    print(json.dumps({"manifest_sha256":sha(output/"manifest.json"),"summary":summary},indent=2),flush=True)


def audit(output,digest,*,allow_fixture=False):
    import torch
    from safetensors.torch import load as load_bytes
    if sha(output/"manifest.json")!=digest:raise ValueError("changed externally trusted manifest")
    m=strict((output/"manifest.json").read_text(encoding="utf-8"));s=strict((output/"summary.json").read_text(encoding="utf-8"))
    kind=m["evidence_kind"]
    if kind not in ("nonscientific_installed_model_engineering","software_fixture") or kind=="software_fixture" and not allow_fixture:
        raise ValueError("software fixture is not installed-model evidence")
    if (m["schema"]!="mapped-cpu-preflight-manifest-v1"
            or not exact(m["profile"],PROFILE) or m["working_tree_dirty"] is not False
            or m["model"]!="Qwen/Qwen2.5-1.5B-Instruct" or m["revision"]!="989aa7980e4cf806f80c7fef2b1adb7bc71aa306"
            or type(m["git_commit"]) is not str or re.fullmatch("[0-9a-f]{40}",m["git_commit"]) is None):raise ValueError("changed execution identity")
    check_runtime(m["packages"],m["python"])
    if not exact(inventory(output),m["files"]):raise ValueError("changed artifact inventory")
    if sum(p.stat().st_size for p in output.rglob("*") if p.is_file())>64*1024**2:
        raise ValueError("engineering artifact reserve exceeded")
    sources=set(SOURCES)|{PROTOCOL.relative_to(ROOT).as_posix()}
    if set(m["source_sha256"])!=sources:raise ValueError("changed source inventory")
    for rel,d in m["source_sha256"].items():
        if sha(ROOT/rel)!=d or sha(output/"source-snapshot"/rel)!=d:raise ValueError("changed source bytes")
    files=check_baseline()
    if not exact(files,m["model_files_sha256"]):raise ValueError("changed model identity")
    for name,d in files.items():
        if sha(Path(m["model_dir"])/name)!=d:raise ValueError("changed installed asset")
    layout=header(Path(m["model_dir"])/"model.safetensors")
    if hashlib.sha256(layout["header_bytes"]).hexdigest()!=m["weight_header_sha256"]:raise ValueError("changed mapped header")
    if not exact(strict((output/"ledger.json").read_text(encoding="utf-8")),LEDGER):raise ValueError("changed IDs")
    expected_files={"ledger.json","summary.json","events.jsonl",*("source-snapshot/"+p for p in sources),*(f"raw/{i}.safetensors" for i in range(3))}
    if set(m["files"])!=expected_files:raise ValueError("wrong terminal inventory")
    for key in ("elapsed_seconds","setup_seconds","trim_seconds"):
        if type(s[key]) not in (int,float) or not math.isfinite(s[key]) or not 0<=s[key]<120:raise ValueError("invalid timing")
    if s["status"]!="completed" or type(s["actual_calls"]) is not int or s["actual_calls"]!=3 or type(s["maximum_calls"]) is not int or s["maximum_calls"]!=3:raise ValueError("wrong terminal count")
    resources=s["resources"]
    if kind=="software_fixture":
        if not exact(resources,{"software_fixture_no_resource_measurement":True}):raise ValueError("invalid fixture resources")
    elif (set(resources)!={"minimum_windows_free_bytes","maximum_working_set_bytes","maximum_private_bytes"}
            or any(type(v) is not int or v<=0 for v in resources.values()) or resources["minimum_windows_free_bytes"]<4*1024**3
            or max(resources["maximum_working_set_bytes"],resources["maximum_private_bytes"])>=int(2.5*1024**3)):raise ValueError("invalid resource extrema")
    expected={"constructed":1,**{f"layer:{i}":3 for i in range(28)},"lm_head":3}
    storage={"parameters_including_tied_head":len(layout["entries"])+1,"checkpoint_tensors":len(layout["entries"]),
             "all_parameters_mapped":True,"tied_head":True,"cpu_nonpersistent_rotary":True}
    if not exact(s["trim_counts"],expected) or not exact(s["storage_before"],storage) or not exact(s["storage_after"],storage):raise ValueError("changed trim/storage counts")
    records=[strict(line) for line in (output/"events.jsonl").read_text(encoding="utf-8").splitlines()]
    if len(records)!=3:raise ValueError("wrong call record count")
    torch.set_num_threads(4);torch.use_deterministic_algorithms(True);raws=[]
    previous={"constructed":1}
    for i,r in enumerate(records):
        path=f"raw/{i}.safetensors"
        after={"constructed":1,**{f"layer:{j}":i+1 for j in range(28)},"lm_head":i+1}
        if (type(r["index"]) is not int or r["index"]!=i or r["input_ids"]!=LEDGER[i] or r["raw_path"]!=path or r["raw_sha256"]!=sha(output/path)
                or not exact(r["trim_counts_before"],previous) or not exact(r["trim_counts_after"],after)
                or type(r["forward_seconds"]) not in (int,float) or not math.isfinite(r["forward_seconds"]) or not 0<=r["forward_seconds"]<120):raise ValueError("changed call/trim provenance")
        raw=load_bytes((output/path).read_bytes());check_raw(raw,r["trace"],len(LEDGER[i]));raws.append(raw);previous=after
    check_times(s,records)
    if not exact(decide(raws,records,s["setup_seconds"]),s["result"]):raise ValueError("changed raw parity/planning decision")
    return {"status":"completed","calls":3,"decision":s["result"]["decision"],"manifest_sha256":digest,
            "evidence_kind":kind,"scope":"nonscientific memory engineering only"}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model-dir",type=Path,default=Path("D:/ic-data/qwen-1.5b-instruct"));parser.add_argument("--output",type=Path)
    parser.add_argument("--audit",type=Path);parser.add_argument("--manifest-sha256")
    args=parser.parse_args()
    if args.audit:
        if not args.manifest_sha256:parser.error("external manifest digest required")
        print(json.dumps(audit(args.audit,args.manifest_sha256),indent=2))
    else:
        if args.output is None:parser.error("new output required")
        run(args.model_dir,args.output)


if __name__=="__main__":main()
