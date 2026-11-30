"""Actual runner/audit on retained, explicitly labeled software fixtures only."""

import argparse
from copy import deepcopy
import json
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import torch
from safetensors.torch import load as load_bytes,save_file

import run_referent_v1 as runner
from plan import render
from preflight import preflight


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path,required=True)
    args = parser.parse_args()
    if args.output.exists():
        raise FileExistsError(args.output)
    args.output.mkdir(parents=True)
    torch.set_num_threads(4)
    torch.use_deterministic_algorithms(True)
    import checkpoints
    import referent_resources
    ledger = render()
    model_dir = Path("D:/ic-data/qwen-1.5b-instruct")
    encoded = preflight(model_dir)
    rows = {tuple(encoded["layouts"][r["id"]]["input_ids"]):r for r in ledger["rows"]}
    signature = checkpoints.build_signature(model_dir,"qwen15")
    signature["evidence_kind"] = "software_fixture"
    original_git = runner.subprocess.check_output
    guard = SimpleNamespace(check=lambda:None,read=lambda:{"software_fixture_no_resource_measurement":True})
    passed = []

    def check(name,condition):
        if not condition:
            raise AssertionError(name)
        passed.append({"name":name,"passes":True})

    def fake_git(command,**kwargs):
        return "" if command == ["git","status","--porcelain"] else original_git(command,**kwargs)

    def fake_forward(_reader,layout,arm="clean",source=None,suffix=None,*,mode="full"):
        if mode == "forward_error":
            raise RuntimeError("deliberate pre-return exception")
        r = rows[tuple(layout["input_ids"])]
        named = r["referent"] is not None
        before = torch.full((1536,),0. if not named else (1. if r["referent"] == 0 else -1.),dtype=torch.bfloat16)
        h24 = torch.full((1536,),0. if not named else (1. if r["class"] == 0 else -1.),dtype=torch.bfloat16)
        color = r["color_index"]
        position = layout["wrong_index"] if arm == "wrong" else layout["boundary_index"]
        edit_before,edit_after = before.clone(),before.clone()
        boundary_after = before.clone()
        if arm != "clean":
            edit_after = source.clone()
            if arm != "wrong":
                boundary_after = source.clone()
                i = 0 if source[0] > 0 else 1
                if arm in ("main","mismatch"):
                    h24.fill_(1. if (i ^ r["order"]) == 0 else -1.)
                    color = int(i != r["assignment"])
        if mode == "degenerate" and r["partition"] == "fit":
            h24.zero_()
        if mode == "calibration_fail" and r["partition"] == "calibration":
            h24.zero_()
        if mode == "branch_mutation" and r["partition"] == "calibration" and suffix == 1:
            h24[0] += .125
        logits = torch.full((151936,),-20.,dtype=torch.bfloat16)
        L = 0. if color is None else (1.25 if color == 0 else -1.25)
        logits[encoded["target_ids"][0]] = L/2
        logits[encoded["target_ids"][1]] = -L/2
        if mode == "invalid_projection":
            logits[0] = float("nan")
        raw = {"h14_boundary_before":before,"h14_wrong_before":before.clone(),"h14_boundary_after":boundary_after,
               "edit_before":edit_before,"edit_after":edit_after,"h24":h24,"projected_logits":logits}
        trace = {"hook_calls":{"14":1,"24":1},"boundary_index":layout["boundary_index"],
                 "edit_position":position,"changed_positions":[] if torch.equal(edit_before,edit_after) else [position]}
        return raw,trace

    def fixture_run(name,mode):
        directory = args.output/name
        with patch.object(runner,"PROTOCOL",SimpleNamespace(read_text=lambda **kw:"Status: frozen before neural inference.")), \
             patch.object(runner.subprocess,"check_output",fake_git), \
             patch.object(referent_resources,"start_guard",lambda:guard), \
             patch.object(checkpoints,"build_signature",lambda *_:deepcopy(signature)), \
             patch.object(checkpoints,"make_reader",lambda *_:None), \
             patch.object(runner,"forward",lambda *a,**kw:fake_forward(*a,**kw,mode=mode)):
            runner.run(model_dir,directory)
        return directory

    for name,mode,count in (("degenerate","degenerate",32),("calibration-fail","calibration_fail",128),("full","full",788)):
        directory = fixture_run(name,mode)
        digest = runner.sha(directory/"manifest.json")
        torch.set_num_threads(8)
        result = runner.audit(directory,digest,allow_fixture=True)
        check(name+"_terminal_raw_reconstruction_from_eight_threads",result["calls"] == count
              and result["evidence_kind"] == "software_fixture" and torch.get_num_threads() == 4)
        try:
            runner.audit(directory,digest)
        except ValueError as error:
            check(name+"_rejected_as_neural_evidence","software fixtures" in str(error))
        else:
            raise AssertionError("fixture claimed as neural evidence")
    directory = args.output/"full"
    summary = json.loads((directory/"summary.json").read_bytes())
    check("retained_positive_fixture_complete_controls",summary["result"]["qualified_groups_out_of_4"] == 4
          and summary["result"]["decision"] == "consider_separate_history_specification")
    for name,mode,error in (("invalid-projection","invalid_projection",ValueError),("branch-mutation","branch_mutation",ValueError),
                            ("forward-error","forward_error",RuntimeError)):
        try:
            fixture_run(name,mode)
        except error:
            if mode == "invalid_projection":
                raw = load_bytes((args.output/name/"raw/0000.safetensors").read_bytes())
                check("returned_nonfinite_raw_retained",bool(torch.isnan(raw["projected_logits"]).any()))
            elif mode == "branch_mutation":
                check("branch_mutation_blocks_before_evaluation",len(list((args.output/name/"raw").glob("*.safetensors"))) == 128
                      and not (args.output/name/"summary.json").exists())
            else:
                check("pre_return_error_claims_no_raw",not (args.output/name/"raw").exists())
        else:
            raise AssertionError(mode+" accepted")
    original_manifest = (directory/"manifest.json").read_bytes()
    originals = {}

    def retain(relative):
        if relative not in originals:
            originals[relative] = (directory/relative).read_bytes()

    def put(relative,value):
        retain(relative)
        (directory/relative).write_bytes((json.dumps(value,indent=2,allow_nan=False)+"\n").encode())

    def read(relative):
        return json.loads((directory/relative).read_bytes())

    def fault(name,mutate,manifest_mutate=None):
        originals.clear()
        try:
            mutate()
            manifest = json.loads(original_manifest)
            manifest["files"] = runner.file_inventory(directory)
            if manifest_mutate:
                manifest_mutate(manifest)
            (directory/"manifest.json").write_bytes((json.dumps(manifest,indent=2)+"\n").encode())
            rebound = runner.sha(directory/"manifest.json")
            try:
                runner.audit(directory,rebound,allow_fixture=True)
            except (ValueError,KeyError) as error:
                passed.append({"name":name,"passes":True,"rebound_manifest_sha256":rebound,"error":str(error)})
            else:
                raise AssertionError(name+" accepted")
        finally:
            for relative,raw in originals.items():
                (directory/relative).write_bytes(raw)
            (directory/"manifest.json").write_bytes(original_manifest)

    def summary_value(key,value):
        data = read("summary.json")
        data[key] = value
        put("summary.json",data)

    def derived_change():
        data = read("derived.json")
        data[next(iter(data))]["r"] += 1
        put("derived.json",data)

    def decision_change():
        data = read("summary.json")
        data["result"]["qualified_groups_out_of_4"] = 3
        put("summary.json",data)

    def event_change(transform):
        data = [json.loads(s) for s in (directory/"events.jsonl").read_text(encoding="utf-8").splitlines()]
        transform(data)
        retain("events.jsonl")
        (directory/"events.jsonl").write_text("".join(json.dumps(r)+"\n" for r in data),encoding="utf-8",newline="\n")

    def raw_change(index,field,operation):
        relative = f"raw/{index:04d}.safetensors"
        retain(relative)
        data = load_bytes((directory/relative).read_bytes())
        operation(data[field])
        save_file(data,str(directory/relative))
        event_change(lambda records:records[index].update(raw_sha256=runner.sha(directory/relative)))

    def fitted_change():
        retain("fitted.safetensors")
        data = load_bytes((directory/"fitted.safetensors").read_bytes())
        data["m"][0] += .1
        save_file(data,str(directory/"fitted.safetensors"))

    def coordinated_before_change(arm):
        records = [json.loads(s) for s in (directory/"events.jsonl").read_text(encoding="utf-8").splitlines()]
        cell = next(r["call"]["cell_id"] for r in records if r["call"]["arm"] == arm
                    and r["call"]["row_id"].startswith("eval02:"))
        for record in records:
            if record["call"]["arm"] == arm and record["call"]["cell_id"] == cell:
                relative = record["raw_path"]
                retain(relative)
                data = load_bytes((directory/relative).read_bytes())
                data["h14_wrong_before" if arm == "wrong" else "h14_boundary_before"].fill_(7)
                data["edit_before"].fill_(7)
                save_file(data,str(directory/relative))
                record["raw_sha256"] = runner.sha(directory/relative)
        retain("events.jsonl")
        (directory/"events.jsonl").write_text("".join(json.dumps(r)+"\n" for r in records),encoding="utf-8",newline="\n")

    fault("reject_rebound_derived",derived_change)
    fault("reject_rebound_scientific_decision",decision_change)
    fault("reject_rebound_fitted_coordinates",fitted_change)
    fault("reject_boolean_count",lambda:summary_value("actual_calls",True))
    fault("reject_boolean_elapsed",lambda:summary_value("elapsed_scoring_seconds",True))
    fault("reject_negative_elapsed",lambda:summary_value("elapsed_scoring_seconds",-1))
    fault("reject_cap_elapsed",lambda:summary_value("elapsed_scoring_seconds",1800))
    fault("reject_fixture_resource_laundering",lambda:summary_value("resources",{"minimum_windows_free_bytes":10*1024**3}))
    fault("reject_boolean_commit",lambda:None,lambda m:m.update(git_commit=True))
    fault("reject_changed_profile",lambda:None,lambda m:m["signature"].update(edit_block_input_zero_indexed=13))
    fault("reject_boolean_hook_count",lambda:event_change(lambda records:records[0]["trace"]["hook_calls"].update({"14":True})))
    fault("reject_reordered_calls",lambda:event_change(lambda records:records.reverse()))
    main_index = next(i for i,c in enumerate(ledger["calls"]) if c["arm"] == "main")
    fault("reject_source_descriptor_swap",lambda:event_change(lambda records:records[main_index]["call"].update(source_id="cal01:clear:o0:h0:i0")))
    fault("reject_rebound_copy_bytes",lambda:raw_change(main_index,"edit_after",lambda t:t.add_(1)))
    for arm in ("main","mismatch","wrong"):
        fault("reject_coordinated_host_before_"+arm,lambda arm=arm:coordinated_before_change(arm))
    cal_branch = next(i for i,c in enumerate(ledger["calls"]) if c["phase"] == "calibration_diagnostic" and c["suffix"] == 1)
    fault("reject_rebound_branch_boundary_mutation",lambda:raw_change(cal_branch,"h24",lambda t:t.add_(.125)))
    repeat_index = 784
    fault("reject_rebound_repeat_logits",lambda:raw_change(repeat_index,"projected_logits",lambda t:t[0].add_(1)))
    fault("reject_rebound_nonfinite_projection",lambda:raw_change(0,"projected_logits",lambda t:t[0].fill_(float("nan"))))
    trusted = runner.sha(directory/"manifest.json")
    try:
        runner.audit(directory,"0"*64,allow_fixture=True)
    except ValueError:
        check("independent_manifest_digest_required",True)
    else:
        raise AssertionError("untrusted digest accepted")
    check("restored_positive_artifact_audits",runner.audit(directory,trusted,allow_fixture=True)["calls"] == 788)
    result = {"status":"retained_software_fixtures_only_no_model_weights_loaded","count":len(passed),"passed":passed,
              "fixture_manifest_sha256":{name:runner.sha(args.output/name/"manifest.json") for name in ("degenerate","calibration-fail","full")}}
    runner.write_json(args.output/"controls.json",result)
    print(json.dumps(result,indent=2))


if __name__ == "__main__":
    main()
