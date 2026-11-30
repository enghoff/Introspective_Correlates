"""Exercise retained engineering records without an installed-model forward."""

from copy import deepcopy
import contextlib
import io
import json
from pathlib import Path
import sys
from types import SimpleNamespace
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import run_mapped_preflight_v1 as run


def main():
    import torch
    from safetensors.torch import load,save_file
    output=Path(sys.argv[1]);output.mkdir(parents=True,exist_ok=False)
    torch.set_num_threads(4)
    model=Path("D:/ic-data/qwen-1.5b-instruct")
    model_files=run.check_baseline()
    layout=run.header(model/"model.safetensors")
    storage={"parameters_including_tied_head":len(layout["entries"])+1,
             "checkpoint_tensors":len(layout["entries"]),"all_parameters_mapped":True,
             "tied_head":True,"cpu_nonpersistent_rotary":True}
    reference=load((run.BASELINE/"0-full.safetensors").read_bytes())["logits"]
    fixture_resources={"software_fixture_no_resource_measurement":True}
    passed=[];real_sha=run.sha;real_text=Path.read_text

    def sha(path):
        p=Path(path)
        if p.parent==model and p.name in model_files:return model_files[p.name]
        return real_sha(p)

    def text(path,*args,**kwargs):
        if path==run.PROTOCOL:return "Status: frozen before installed-model inference."
        return real_text(path,*args,**kwargs)

    def execute(dest,fault=None):
        trimmer=SimpleNamespace(counts={"constructed":1},elapsed_seconds=.001)
        reader=SimpleNamespace(trimmer=trimmer,check_storage=lambda:deepcopy(storage))
        calls=[0]
        def observe(_reader,ids):
            i=calls[0];calls[0]+=1
            if fault=="before_return" and i==1:raise RuntimeError("synthetic pre-return failure")
            for label in [*(f"layer:{j}" for j in range(28)),"lm_head"]:
                trimmer.counts[label]=trimmer.counts.get(label,0)+1
            raw={"logits":reference.clone() if i==0 else torch.zeros(len(ids),151936,dtype=torch.bfloat16),
                 "h14":torch.zeros(1536,dtype=torch.bfloat16),"h24":torch.ones(1536,dtype=torch.bfloat16)}
            if fault=="nan" and i==1:raw["h24"][0]=float("nan")
            return raw,{"14":1,"24":1}
        with patch.object(run,"KIND","software_fixture"),patch.object(run,"sha",sha), \
             patch.object(run,"make_reader",lambda p:reader),patch.object(run,"observe",observe), \
             patch.object(run,"start_guard",lambda:SimpleNamespace(check=lambda:None,read=lambda:fixture_resources)), \
             patch.object(run.subprocess,"check_output",lambda cmd,**kw:"" if "status" in cmd else "a"*40), \
             patch.object(Path,"read_text",text),contextlib.redirect_stdout(io.StringIO()):
            run.run(model,dest)

    full=output/"complete"
    execute(full)
    original={p.relative_to(full):p.read_bytes() for p in full.rglob("*") if p.is_file()}
    digest=real_sha(full/"manifest.json")
    def audit(trusted=None):
        with patch.object(run,"sha",sha):return run.audit(full,trusted or real_sha(full/"manifest.json"),allow_fixture=True)
    assert audit(digest)["calls"]==3;passed.append("actual_runner_complete_retained_fixture")
    try:
        with patch.object(run,"sha",sha):run.audit(full,digest)
    except ValueError as e:assert "fixture" in str(e)
    else:raise AssertionError("fixture accepted as model evidence")
    passed.append("production_audit_rejects_fixture")

    def restore():
        for p in full.rglob("*"):
            if p.is_file() and p.relative_to(full) not in original:p.unlink()
        for rel,data in original.items():(full/rel).write_bytes(data)

    def rebound():
        m=json.loads((full/"manifest.json").read_bytes());m["files"]=run.inventory(full)
        (full/"manifest.json").write_text(json.dumps(m,indent=2)+"\n",encoding="utf-8")

    def reject(name,mutate,reason):
        restore();mutate();rebound()
        try:audit()
        except (ValueError,KeyError) as e:assert reason in str(e),(name,str(e))
        else:raise AssertionError(name+" accepted")
        passed.append(name)

    def change_summary(fn):
        p=full/"summary.json";s=json.loads(p.read_bytes());fn(s);p.write_text(json.dumps(s)+"\n",encoding="utf-8")
    def change_event(fn):
        p=full/"events.jsonl";r=[json.loads(x) for x in p.read_text().splitlines()];fn(r)
        p.write_text("".join(json.dumps(x)+"\n" for x in r),encoding="utf-8")
    reject("rebound_changed_parity_decision",lambda:change_summary(lambda s:s["result"].update(baseline_full_matrix_exact=False)),"raw parity")
    reject("rebound_boolean_call_count",lambda:change_summary(lambda s:s.update(actual_calls=True)),"terminal count")
    reject("rebound_nonfinite_timing",lambda:change_summary(lambda s:s.update(setup_seconds=float("nan"))),"nonfinite JSON")
    reject("reproduced_trim_exceeds_elapsed",lambda:change_summary(lambda s:s.update(trim_seconds=119)),"timing intervals")
    reject("setup_exceeds_elapsed",lambda:change_summary(lambda s:s.update(setup_seconds=119)),"timing intervals")
    reject("forward_exceeds_elapsed",lambda:change_event(lambda r:r[2].update(forward_seconds=119)),"timing intervals")
    def impossible_sum():
        change_summary(lambda s:s.update(elapsed_seconds=1,setup_seconds=.6))
        change_event(lambda events:[r.update(forward_seconds=.2) for r in events])
    reject("sum_intervals_exceeds_elapsed",impossible_sum,"timing intervals")
    reject("rebound_missing_trim",lambda:change_summary(lambda s:s["trim_counts"].update(lm_head=2)),"trim/storage")
    reject("rebound_lost_mapped_storage",lambda:change_summary(lambda s:s["storage_after"].update(all_parameters_mapped=False)),"trim/storage")
    reject("rebound_wrong_ids",lambda:change_event(lambda r:r[1]["input_ids"].__setitem__(0,1)),"call/trim provenance")
    reject("rebound_wrong_capture_count",lambda:change_event(lambda r:r[0]["trace"].update({"14":True})),"capture count")
    reject("rebound_wrong_trim_history",lambda:change_event(lambda r:r[1]["trim_counts_before"].update(lm_head=0)),"call/trim provenance")
    reject("rebound_missing_event",lambda:change_event(lambda r:r.pop()),"record count")
    reject("rebound_unexpected_file",lambda:(full/"extra").write_text("extra"),"terminal inventory")
    reject("rebound_source_snapshot_change",lambda:(full/"source-snapshot/pilot/mapped/loader.py").write_text("changed"),"source bytes")
    def corrupt_raw():
        p=full/"raw/1.safetensors";r=load(p.read_bytes());r["h14"][0]=float("nan");save_file(r,str(p))
        change_event(lambda events:events[1].update(raw_sha256=real_sha(p)))
    reject("rebound_nonfinite_returned_tensor",corrupt_raw,"raw tensor")
    restore();change_summary(lambda s:s.update(actual_calls=2))
    try:audit(digest)
    except ValueError as e:assert "trusted manifest" not in str(e) # file inventory is checked next
    else:raise AssertionError("changed original inventory accepted")
    passed.append("original_digest_rejects_changed_artifact")
    restore();assert audit(digest)["calls"]==3

    for fault in ("nan","before_return"):
        dest=output/fault
        try:execute(dest,fault)
        except (ValueError,RuntimeError):pass
        else:raise AssertionError("injected failure did not stop")
        assert (dest/"raw/0.safetensors").is_file() and not (dest/"summary.json").exists()
        assert (dest/"raw/1.safetensors").is_file() is (fault=="nan")
        if fault=="nan":assert torch.isnan(load((dest/"raw/1.safetensors").read_bytes())["h24"][0])
        passed.append("partial_retention_"+fault)
    # Independent threshold checks use retained arrays, no additional forward.
    records=[json.loads(x) for x in (full/"events.jsonl").read_text().splitlines()]
    raws=[load((full/f"raw/{i}.safetensors").read_bytes()) for i in range(3)]
    assert run.decide(raws,records,0)["decision"]=="consider_separate_execution_amendment"
    slow=deepcopy(records);slow[2]["forward_seconds"]=2
    assert run.decide(raws,slow,0)["decision"]=="close_mapped_execution_instance"
    passed.extend(["exact_parity_planning_pass","fixed_slow_planning_closure"])
    report={"scope":"labeled software fixtures; no installed-model forward or native resources",
            "count":len(passed),"passed":passed,"complete_manifest_sha256":digest}
    (output/"controls.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(report,indent=2))


if __name__=="__main__":main()
