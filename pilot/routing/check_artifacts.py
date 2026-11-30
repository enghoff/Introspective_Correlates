"""Exercise production retention/audit with labeled synthetic artifacts only."""

import argparse
from copy import deepcopy
import json
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import torch
from safetensors.torch import load_file, load as load_bytes

import run_routing_v1 as runner
from plan import render


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists():
        raise FileExistsError(args.output)
    args.output.mkdir(parents=True)
    torch.set_num_threads(4)
    import checkpoints
    import resources

    ledger = render()
    rows = {row["id"]: row for row in ledger["rows"]}
    model_dir = Path("D:/ic-data/qwen-1.5b-instruct")
    # Hash installed assets, never load their tensors or instantiate their model.
    signature = checkpoints.build_signature(model_dir, "qwen15")
    signature["evidence_kind"] = "software_fixture"
    passed = []
    original_git = runner.subprocess.check_output

    def fixture_git(command, **kwargs):
        if command == ["git", "status", "--porcelain"]:
            return ""  # Isolated test only; real source freeze remains unfrozen.
        return original_git(command, **kwargs)

    guard = SimpleNamespace(check=lambda: None, read=lambda: {"software_fixture_no_resource_measurement": True})

    def fake_forward(_reader, layout, arm, fitted=None, *, mode="full"):
        if mode == "forward_error":
            raise RuntimeError("deliberate forward exception before raw return")
        row = rows[layout["row_id"]]
        controller = row["external_controller"] or ("H" if arm in ("a_plus", "b_plus") else "L")
        sign = 1 if controller == "H" else -1
        base = sign * 0.5 if row["partition"] != "evaluation" else 0.0
        before = torch.full((1536,), base, dtype=torch.bfloat16)
        after = before.clone()
        edited = arm not in ("clean", "sham")
        position = layout["noun_spans"]["H"]["token_indices"][-1] if arm.startswith("wrong_") else layout["who_index"]
        if edited:
            key = "d_a" if arm.startswith(("a_", "wrong_")) else "d_b" if arm.startswith("b_") else "irrelevant"
            direction_sign = 1 if arm.endswith("_plus") else -1
            after = (before.float() + direction_sign * fitted[key].float() / 2).to(torch.bfloat16)
        h20 = torch.full((1536,), float(sign), dtype=torch.bfloat16)
        if mode == "degenerate" and row["partition"] == "readout_fit":
            h20.zero_()
        if mode == "calibration_fail" and row["partition"] == "calibration":
            h20.zero_()
        y = (0.5 if row["external_controller"] else 0.2) * row["n" + controller]
        logits = torch.full((151936,), -20.0, dtype=torch.bfloat16)
        for index in range(0, 6, 2):
            logits[layout["target_ids"][index]] = -y / 2
            logits[layout["target_ids"][index + 1]] = y / 2
        if mode == "invalid_projection":
            logits[0] = float("nan")
        raw = {
            "h10_who_before": before.clone(),
            "h10_who_after": after.clone() if position == layout["who_index"] else before.clone(),
            "edit_before": before, "edit_after": after,
            "applied_delta": after.float() - before.float(), "h20": h20, "projected_logits": logits,
        }
        trace = {"hook_calls": {"10": 1, "20": 1}, "edit_position": position,
                 "changed_positions": [position] if not torch.equal(before, after) else []}
        return raw, trace

    def fixture_run(name, mode):
        directory = args.output / name
        with patch.object(runner, "PROTOCOL", SimpleNamespace(read_text=lambda **kwargs: "Status: frozen before neural inference.")), \
             patch.object(runner.subprocess, "check_output", fixture_git), \
             patch.object(resources, "start_guard", lambda: guard), \
             patch.object(checkpoints, "build_signature", lambda *_: deepcopy(signature)), \
             patch.object(checkpoints, "make_reader", lambda *_: None), \
             patch.object(runner, "forward", lambda *args, **kwargs: fake_forward(*args, **kwargs, mode=mode)):
            runner.run(model_dir, directory)
        return directory

    def check(name, condition):
        if not condition:
            raise AssertionError(name)
        passed.append({"name": name, "passes": True})

    for name, mode, count in (("degenerate", "degenerate", 64), ("calibration-fail", "calibration_fail", 96), ("full", "full", 580)):
        directory = fixture_run(name, mode)
        digest = runner.sha(directory / "manifest.json")
        result = runner.audit(directory, digest, allow_fixture=True)
        check(name + "_raw_reconstruction_and_terminal_gate", result["calls"] == count and result["evidence_kind"] == "software_fixture")
        try:
            runner.audit(directory, digest)
        except ValueError as error:
            check(name + "_cannot_be_scored_as_language_model_evidence", "software fixtures" in str(error))
        else:
            raise AssertionError("fixture accepted in production audit")
    try:
        fixture_run("invalid-projection", "invalid_projection")
    except ValueError:
        retained = load_file(str(args.output / "invalid-projection/raw/0000.safetensors"), device="cpu")
        check("raw_survives_postreturn_numeric_failure", bool(torch.isnan(retained["projected_logits"]).any()))
    else:
        raise AssertionError("invalid projection accepted")
    try:
        fixture_run("forward-error", "forward_error")
    except RuntimeError:
        check("pre_return_exception_claims_no_raw_retention", not (args.output / "forward-error/raw").exists())
    else:
        raise AssertionError("deliberate forward failure accepted")

    directory = args.output / "full"
    original_manifest = (directory / "manifest.json").read_bytes()
    trusted = runner.sha(directory / "manifest.json")
    originals = {}

    def retain(relative):
        if relative not in originals:
            originals[relative] = (directory / relative).read_bytes()

    def put(relative, value):
        retain(relative)
        (directory / relative).write_bytes((json.dumps(value, indent=2, allow_nan=False) + "\n").encode())

    def json_at(relative):
        return json.loads((directory / relative).read_bytes())

    def fault(name, mutate, mutate_manifest=None):
        originals.clear()
        try:
            mutate()
            manifest = json.loads(original_manifest)
            manifest["files"] = runner.file_inventory(directory)
            if mutate_manifest is not None:
                mutate_manifest(manifest)
            (directory / "manifest.json").write_bytes((json.dumps(manifest, indent=2) + "\n").encode())
            rebound = runner.sha(directory / "manifest.json")
            try:
                runner.audit(directory, rebound, allow_fixture=True)
            except ValueError as error:
                passed.append({"name": name, "passes": True, "rebound_local_manifest_sha256": rebound, "error": str(error)})
            else:
                raise AssertionError(name + " accepted")
        finally:
            for relative, raw in originals.items():
                (directory / relative).write_bytes(raw)
            (directory / "manifest.json").write_bytes(original_manifest)

    def change_derived():
        data = json_at("derived.json")
        data[next(iter(data))]["r"] += 1
        put("derived.json", data)

    def change_summary():
        data = json_at("summary.json")
        data["result"]["natural_attachment_qualified"] = True
        put("summary.json", data)

    def change_encoded():
        data = json_at("encoded-plan.json")
        data["rows"][0]["target_ids"][0] = True
        put("encoded-plan.json", data)

    def change_trace():
        retain("events.jsonl")
        lines = (directory / "events.jsonl").read_text(encoding="utf-8").splitlines()
        data = json.loads(lines[0])
        data["trace"]["hook_calls"]["10"] = True
        lines[0] = json.dumps(data)
        (directory / "events.jsonl").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")

    fault("rebound_boolean_git_commit", lambda: None, lambda value: value.update(git_commit=True))
    fault("rebound_short_git_commit", lambda: None, lambda value: value.update(git_commit="abc"))
    for name, value in (("boolean", True), ("negative", -1), ("out_of_guard", 840)):
        def change_elapsed(value=value):
            data = json_at("summary.json")
            data["elapsed_scoring_seconds"] = value
            put("summary.json", data)
        fault("rebound_" + name + "_elapsed", change_elapsed)
    def resources_fault(value):
        data = json_at("summary.json")
        data["resources"] = value
        put("summary.json", data)
    fault("rebound_fixture_resource_schema", lambda: resources_fault({"software_fixture_no_resource_measurement": 1}))
    for name, value in (("boolean", {"minimum_windows_free_bytes": True, "maximum_working_set_bytes": 1, "maximum_private_bytes": 1}),
                        ("below_free_guard", {"minimum_windows_free_bytes": 1, "maximum_working_set_bytes": 1, "maximum_private_bytes": 1}),
                        ("process_at_guard", {"minimum_windows_free_bytes": 9 * 1024 ** 3, "maximum_working_set_bytes": 6 * 1024 ** 3, "maximum_private_bytes": 1})):
        fault("rebound_real_resource_" + name, lambda value=value: resources_fault(value),
              lambda manifest: manifest.update(evidence_kind="language_model_run"))

    fault("rebound_derived_metric", change_derived)
    fault("rebound_unsupported_claim", change_summary)
    fault("rebound_boolean_target_layout", change_encoded)
    fault("rebound_boolean_hook_count", change_trace)

    def raw_fault(which, change, *, repair_derived=False):
        retain("events.jsonl")
        records = [json.loads(line) for line in (directory / "events.jsonl").read_text(encoding="utf-8").splitlines()]
        index = next(i for i, record in enumerate(records) if which(record["call"]))
        record = records[index]
        relative = record["raw_path"]
        retain(relative)
        # The fixture intentionally overwrites this file. Reading its bytes
        # avoids Windows' prohibition on overwriting a live mapped section.
        tensors = load_bytes((directory / relative).read_bytes())
        change(tensors)
        # Retained fixture originals live in memory for restoration; these are
        # intentionally mutable fault-injection artifacts, never study records.
        from safetensors.torch import save_file
        save_file(tensors, str(directory / relative))
        record["raw_sha256"] = runner.sha(directory / relative)
        (directory / "events.jsonl").write_text("".join(json.dumps(r) + "\n" for r in records), encoding="utf-8", newline="\n")
        if repair_derived:
            data = json_at("derived.json")
            encoded = json_at("encoded-plan.json")
            layout = next(r for r in encoded["rows"] if r["row_id"] == record["call"]["row_id"])
            fitted = load_file(str(directory / "fitted.safetensors"), device="cpu")
            data[record["call"]["id"]] = runner.reduce(tensors, layout, fitted)
            put("derived.json", data)
            summary = json_at("summary.json")
            summary["result"] = runner.summarize(ledger, data)
            put("summary.json", summary)

    def shift_h20(tensors):
        tensors["h20"][0] += 1

    def truncate_projection(tensors):
        tensors["projected_logits"] = tensors["projected_logits"][:151665]

    fault("rebound_raw_vocabulary_truncation", lambda: raw_fault(lambda call: call["id"] == ledger["calls"][0]["id"], truncate_projection))
    fault("rebound_discovery_features", lambda: raw_fault(lambda call: call["id"] == "grandson-captain:higher_only:SS:clean", shift_h20))
    fault("rebound_repeat_with_repaired_derived_summary", lambda: raw_fault(lambda call: call["repeat_of"] is not None, shift_h20, repair_derived=True))
    fault("rebound_sham_with_repaired_derived_summary", lambda: raw_fault(lambda call: call["id"] == "brother-pilot:ambiguous:SS:sham", shift_h20, repair_derived=True))

    def change_fitted():
        relative = "fitted.safetensors"
        retain(relative)
        values = load_bytes((directory / relative).read_bytes())
        values["d_a"][0] += 1
        from safetensors.torch import save_file
        save_file(values, str(directory / relative))

    def missing_event():
        retain("events.jsonl")
        lines = (directory / "events.jsonl").read_text(encoding="utf-8").splitlines()
        (directory / "events.jsonl").write_text("\n".join(lines[:-1]) + "\n", encoding="utf-8", newline="\n")

    def change_archived_source():
        relative = "source-snapshot/pilot/routing/score.py"
        retain(relative)
        (directory / relative).write_bytes(originals[relative] + b"\n# deliberate archive corruption\n")

    fault("rebound_fitted_direction", change_fitted)
    fault("rebound_missing_event", missing_event)
    fault("rebound_archived_source", change_archived_source)
    # A changed manifest remains unacceptable against the original external digest.
    modified = json.loads(original_manifest)
    modified["tampered"] = True
    (directory / "manifest.json").write_bytes((json.dumps(modified) + "\n").encode())
    try:
        runner.audit(directory, trusted, allow_fixture=True)
    except ValueError as error:
        check("original_digest_rejects_rebound_manifest", "trusted manifest" in str(error))
    finally:
        (directory / "manifest.json").write_bytes(original_manifest)
    check("original_positive_fixture_restored", runner.audit(directory, trusted, allow_fixture=True)["calls"] == 580)
    # A separate process deliberately starts with the wrong arithmetic profile.
    # It must reconstruct all terminal paths via the entry point's own setup.
    script = """from pathlib import Path
import sys, torch
sys.path.insert(0, sys.argv[1])
import run_routing_v1 as runner
torch.set_num_threads(8)
assert torch.get_num_threads() == 8
for name in ('full', 'calibration-fail', 'degenerate'):
    p = Path(sys.argv[2]) / name
    result = runner.audit(p, runner.sha(p / 'manifest.json'), allow_fixture=True)
    assert torch.get_num_threads() == 4
    print(name, result['calls'])
"""
    child = subprocess.run([sys.executable, "-c", script, str(runner.HERE), str(args.output.resolve())],
                           capture_output=True, text=True, timeout=180, check=True)
    check("fresh_eight_thread_process_reconstructs_three_terminal_paths", child.stdout.splitlines() == ["full 580", "calibration-fail 96", "degenerate 64"])
    result = {"status": "synthetic_software_artifacts_only_no_language_model_loading_or_inference", "checks": len(passed), "passed": passed}
    runner.write_json(args.output / "control-results.json", result)
    print(json.dumps(result, indent=2), flush=True)


if __name__ == "__main__":
    main()
