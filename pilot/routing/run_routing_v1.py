"""Prospective guarded routing run, raw retention and trusted-digest audit.

The distinctive module name preserves pilot/run.py's checkpoint dependency.
"""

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
from score import calibration, exact, strict_loads, summarize

PROTOCOL = ROOT / "docs/causal-role-routing-development-v1.md"
SOURCES = tuple(sorted(
    [p.relative_to(ROOT).as_posix() for p in HERE.glob("*.py")]
    + ["pilot/syntax/checkpoints.py", "pilot/modeling.py", "pilot/resources.py", "pilot/run.py"]
))
INPUTS = (MATERIAL.relative_to(ROOT).as_posix(), PROTOCOL.relative_to(ROOT).as_posix())
PROFILE = {
    "renderer": "raw_prefix_no_special_tokens", "system": None, "use_cache": False,
    "device": "cpu", "precision": "bfloat16", "attention": "eager", "threads": 4,
    "vocabulary_projection_precision": "bfloat16", "normalization_precision": "float64",
    "edit_block_input_zero_indexed": 10, "readout_block_input_zero_indexed": 20,
    "edit_scale": 0.5, "generation": None, "seed": 1729,
    "deterministic_algorithms": True,
}


def sha(path):
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def write_json(path, value):
    raw = (json.dumps(value, indent=2, allow_nan=False) + "\n").encode("utf-8")
    with Path(path).open("xb") as stream:
        stream.write(raw)


def save_tensors(path, tensors):
    from safetensors.torch import save_file

    path = Path(path)
    pending = path.with_suffix(".pending")
    if path.exists() or pending.exists():
        raise ValueError("refuse retained tensor replacement")
    path.parent.mkdir(parents=True, exist_ok=True)
    save_file(tensors, str(pending))
    pending.replace(path)


def file_inventory(output):
    return {p.relative_to(output).as_posix(): sha(p) for p in sorted(output.rglob("*")) if p.is_file() and p != output / "manifest.json"}


def validate_raw(raw, trace, layout, arm, fitted):
    import torch

    check_trace(raw, trace, layout, arm, fitted)
    projection = raw["projected_logits"]
    if projection.dtype != torch.bfloat16 or tuple(projection.shape) != (151936,) or not torch.isfinite(projection).all():
        raise ValueError("invalid full raw projection")


def raw_equal(left, right):
    import torch

    return set(left) == set(right) and all(torch.equal(left[name], right[name]) for name in left)


def finish(output, manifest, summary, measured=None):
    if measured is not None:
        write_json(output / "derived.json", measured)
    write_json(output / "summary.json", summary)
    manifest["files"] = file_inventory(output)
    # The initial manifest is intentionally replaced by its completed inventory;
    # the independently captured completed digest authenticates later audit input.
    temporary = output / "manifest.completed.pending"
    write_json(temporary, manifest)
    temporary.replace(output / "manifest.json")
    print(json.dumps({
        "manifest_sha256": sha(output / "manifest.json"), "status": summary["status"],
        "actual_calls": summary["actual_calls"], "summary_path": str(output / "summary.json"),
        "decision": summary.get("decision", summary.get("result", {}).get("decision")),
    }, indent=2), flush=True)


def run(model_dir, output):
    if "Status: frozen before neural inference." not in PROTOCOL.read_text(encoding="utf-8"):
        raise ValueError("prospective draft is not frozen for inference")
    if output.exists():
        raise ValueError("preserve existing output directory")
    if subprocess.check_output(["git", "status", "--porcelain"], cwd=ROOT, text=True).strip():
        raise ValueError("freeze a clean commit before scoring")
    from resources import limit_threads, start_guard

    limit_threads()
    guard = start_guard()
    import torch
    from checkpoints import build_signature, make_reader

    torch.set_num_threads(4)
    torch.manual_seed(1729)
    torch.use_deterministic_algorithms(True)
    ledger = render()
    encoded = preflight(model_dir)
    layouts = {row["row_id"]: row for row in encoded["rows"]}
    rows = {row["id"]: row for row in ledger["rows"]}
    signature = build_signature(model_dir, "qwen15")
    signature.update(PROFILE)
    signature["executable_sources_sha256"] = {p: sha(ROOT / p) for p in SOURCES}
    signature["input_sources_sha256"] = {p: sha(ROOT / p) for p in INPUTS}
    signature["planned_ledger_sha256"] = hashlib.sha256(json.dumps(ledger, sort_keys=True).encode()).hexdigest()
    manifest = {
        "signature": signature, "model_dir": str(model_dir),
        "git_commit": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
        "working_tree_dirty": False,
        "evidence_kind": signature.pop("evidence_kind", "language_model_run"),
    }
    output.mkdir(parents=True)
    for relative in (*SOURCES, *INPUTS):
        path = output / "source-snapshot" / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes((ROOT / relative).read_bytes())
    write_json(output / "manifest.json", manifest)
    write_json(output / "ledger.json", ledger)
    write_json(output / "encoded-plan.json", encoded)
    reader = make_reader(model_dir, "qwen15")
    fitted = None
    discovery = {}
    measured = {}
    records = []
    started = time.monotonic()

    from safetensors.torch import load_file

    for index, call in enumerate(ledger["calls"]):
        row = rows[call["row_id"]]
        raw, trace = forward(reader, layouts[row["id"]], call["arm"], fitted)
        relative = f"raw/{index:04d}.safetensors"
        save_tensors(output / relative, raw)
        # Returned raw data survive all subsequent schema/numeric/scoring checks.
        validate_raw(raw, trace, layouts[row["id"]], call["arm"], fitted)
        record = {"call": call, "raw_path": relative, "raw_sha256": sha(output / relative), "trace": trace}
        with (output / "events.jsonl").open("a", encoding="utf-8", newline="\n") as stream:
            stream.write(json.dumps(record, allow_nan=False) + "\n")
        records.append(record)
        if index < 64:
            discovery[call["id"]] = raw
        if index == 63:
            try:
                fitted = fit(ledger, discovery)
            except DegenerateFit as error:
                finish(output, manifest, {
                    "status": "degenerate_instrument", "reason": str(error), "actual_calls": len(records),
                    "maximum_calls": 580, "decision": "close_unqualified_instrument",
                    "elapsed_scoring_seconds": time.monotonic() - started, "resources": guard.read(),
                })
                return
            save_tensors(output / "fitted.safetensors", fitted)
            for old_call in ledger["calls"][:64]:
                measured[old_call["id"]] = reduce(discovery[old_call["id"]], layouts[old_call["row_id"]], fitted)
            discovery.clear()
        elif fitted is not None:
            measured[call["id"]] = reduce(raw, layouts[row["id"]], fitted)
        if index == 95:
            cal = calibration(ledger["rows"], measured)
            if not cal["passes"]:
                finish(output, manifest, {
                    "status": "calibration_failed", "actual_calls": len(records), "maximum_calls": 580,
                    "decision": "close_unqualified_instrument", "calibration": cal,
                    "elapsed_scoring_seconds": time.monotonic() - started, "resources": guard.read(),
                }, measured)
                return
        if call["repeat_of"]:
            original_index = next(i for i, old in enumerate(records[:-1]) if old["call"]["id"] == call["repeat_of"])
            original = load_file(str(output / records[original_index]["raw_path"]), device="cpu")
            if not raw_equal(raw, original):
                raise ValueError("raw repeat differs")
        guard.check()
        if (index + 1) % 32 == 0:
            print(json.dumps({"completed_calls": index + 1, "maximum_calls": 580}), flush=True)
    for row in ledger["rows"]:
        if row["partition"] == "evaluation":
            pair = [next(record for record in records if record["call"]["id"] == row["id"] + ":" + arm) for arm in ("clean", "sham")]
            if not raw_equal(*(load_file(str(output / record["raw_path"]), device="cpu") for record in pair)):
                raise ValueError("actual sham differs from clean")
    finish(output, manifest, {
        "status": "completed", "actual_calls": len(records), "maximum_calls": 580,
        "result": summarize(ledger, measured), "elapsed_scoring_seconds": time.monotonic() - started,
        "resources": guard.read(),
    }, measured)


def audit(output, trusted_digest, *, allow_fixture=False):
    import torch
    from safetensors.torch import load_file

    if sha(output / "manifest.json") != trusted_digest:
        raise ValueError("changed independently trusted manifest")
    manifest = strict_loads((output / "manifest.json").read_text(encoding="utf-8"))
    kind = manifest["evidence_kind"]
    if kind not in ("language_model_run", "software_fixture") or (kind == "software_fixture" and not allow_fixture):
        raise ValueError("software fixtures are not language-model evidence")
    signature = manifest["signature"]
    from checkpoints import SPECS
    spec = SPECS["qwen15"]
    from run import MODEL_FILES
    if (signature["model"] != spec["model"] or signature["revision"] != spec["revision"]
            or set(signature["model_files_sha256"]) != set(MODEL_FILES)
            or signature["model_files_sha256"]["model.safetensors"] != spec["weights"]):
        raise ValueError("changed pinned model identity")
    if not exact({key: signature[key] for key in PROFILE}, PROFILE):
        raise ValueError("changed execution profile")
    # Reductions depend on thread count even in FP64. Reconstruct with the
    # recorded profile, including when invoked from a fresh default process.
    torch.set_num_threads(PROFILE["threads"])
    torch.use_deterministic_algorithms(True)
    if not isinstance(manifest.get("git_commit"), str) or re.fullmatch(r"[0-9a-f]{40}", manifest["git_commit"]) is None:
        raise ValueError("invalid full git commit")
    if set(signature["executable_sources_sha256"]) != set(SOURCES) or set(signature["input_sources_sha256"]) != set(INPUTS):
        raise ValueError("changed source inventory")
    for relative, digest in {**signature["executable_sources_sha256"], **signature["input_sources_sha256"]}.items():
        if sha(ROOT / relative) != digest or sha(output / "source-snapshot" / relative) != digest:
            raise ValueError("changed live or archived source/input")
    for name, digest in signature["model_files_sha256"].items():
        if sha(Path(manifest["model_dir"]) / name) != digest:
            raise ValueError("changed pinned model asset")
    if manifest.get("working_tree_dirty") is not False:
        raise ValueError("run was not recorded clean")
    if not exact(file_inventory(output), manifest["files"]):
        raise ValueError("incomplete/unlisted/changed artifacts")
    ledger = render()
    if not exact(strict_loads((output / "ledger.json").read_text(encoding="utf-8")), ledger):
        raise ValueError("changed plan")
    if hashlib.sha256(json.dumps(ledger, sort_keys=True).encode()).hexdigest() != signature["planned_ledger_sha256"]:
        raise ValueError("changed plan fingerprint")
    encoded = preflight(Path(manifest["model_dir"]))
    if not exact(encoded, strict_loads((output / "encoded-plan.json").read_text(encoding="utf-8"))):
        raise ValueError("changed real tokenizer layout")
    layouts = {r["row_id"]: r for r in encoded["rows"]}
    records = [strict_loads(line) for line in (output / "events.jsonl").read_text(encoding="utf-8").splitlines()]
    summary = strict_loads((output / "summary.json").read_text(encoding="utf-8"))
    elapsed = summary.get("elapsed_scoring_seconds")
    if type(elapsed) not in (int, float) or not math.isfinite(elapsed) or not 0 <= elapsed < 840:
        raise ValueError("invalid scoring elapsed seconds")
    resources = summary.get("resources")
    if kind == "software_fixture":
        if not exact(resources, {"software_fixture_no_resource_measurement": True}):
            raise ValueError("invalid explicit fixture resource metadata")
    else:
        keys = {"minimum_windows_free_bytes", "maximum_working_set_bytes", "maximum_private_bytes"}
        if (not isinstance(resources, dict) or set(resources) != keys
                or any(type(value) is not int or value <= 0 for value in resources.values())
                or resources["minimum_windows_free_bytes"] < 4 * 1024 ** 3
                or max(resources["maximum_working_set_bytes"], resources["maximum_private_bytes"]) >= 6 * 1024 ** 3):
            raise ValueError("invalid or out-of-guard real-run resource metadata")
    expected_count = {"degenerate_instrument": 64, "calibration_failed": 96, "completed": 580}.get(summary["status"])
    if len(records) != expected_count or type(summary["actual_calls"]) is not int or summary["actual_calls"] != expected_count or summary["maximum_calls"] != 580:
        raise ValueError("incomplete/incorrect terminal count")
    expected_files = {"ledger.json", "encoded-plan.json", "events.jsonl", "summary.json"}
    expected_files.update("source-snapshot/" + p for p in (*SOURCES, *INPUTS))
    expected_files.update(f"raw/{i:04d}.safetensors" for i in range(expected_count))
    if expected_count > 64:
        expected_files.update(("fitted.safetensors", "derived.json"))
    if set(manifest["files"]) != expected_files:
        raise ValueError("wrong terminal artifact inventory")
    discovery = {}
    fitted = None
    measured = {}
    by_id = {}
    for index, record in enumerate(records):
        call = ledger["calls"][index]
        relative = f"raw/{index:04d}.safetensors"
        if not exact(record["call"], call) or record["raw_path"] != relative or record["raw_sha256"] != sha(output / relative):
            raise ValueError("changed call/raw descriptor")
        raw = load_file(str(output / relative), device="cpu")
        layout = layouts[call["row_id"]]
        validate_raw(raw, record["trace"], layout, call["arm"], fitted)
        if index < 64:
            discovery[call["id"]] = raw
        if index == 63:
            try:
                fitted = fit(ledger, discovery)
            except DegenerateFit as error:
                if expected_count != 64 or summary.get("reason") != str(error) or summary["decision"] != "close_unqualified_instrument":
                    raise ValueError("inconsistent degenerate-instrument outcome") from error
                return {"status": summary["status"], "calls": len(records), "manifest_sha256": trusted_digest, "evidence_kind": kind}
            if expected_count == 64:
                raise ValueError("spurious degenerate outcome")
            saved = load_file(str(output / "fitted.safetensors"), device="cpu")
            if not raw_equal(fitted, saved):
                raise ValueError("fitted instrument differs from raw means")
            for old in ledger["calls"][:64]:
                measured[old["id"]] = reduce(discovery[old["id"]], layouts[old["row_id"]], fitted)
            discovery.clear()
        elif fitted is not None:
            measured[call["id"]] = reduce(raw, layout, fitted)
        by_id[call["id"]] = record
        if call["repeat_of"]:
            original = load_file(str(output / by_id[call["repeat_of"]]["raw_path"]), device="cpu")
            if not raw_equal(raw, original):
                raise ValueError("changed raw repeat")
    if not exact(measured, strict_loads((output / "derived.json").read_text(encoding="utf-8"))):
        raise ValueError("derived metrics differ from raw reconstruction")
    cal = calibration(ledger["rows"], measured)
    if expected_count == 96:
        if cal["passes"] or not exact(cal, summary["calibration"]) or summary["decision"] != "close_unqualified_instrument":
            raise ValueError("inconsistent calibration closure")
    else:
        for row in ledger["rows"]:
            if row["partition"] == "evaluation":
                if not raw_equal(*(load_file(str(output / by_id[row["id"] + ":" + arm]["raw_path"]), device="cpu") for arm in ("clean", "sham"))):
                    raise ValueError("changed sham")
        if not exact(summarize(ledger, measured), summary["result"]):
            raise ValueError("changed final scientific decision")
    return {"status": summary["status"], "calls": len(records), "manifest_sha256": trusted_digest, "evidence_kind": kind}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model-dir", type=Path, default=Path("D:/ic-data/qwen-1.5b-instruct"))
    parser.add_argument("--output", type=Path)
    parser.add_argument("--audit", type=Path)
    parser.add_argument("--manifest-sha256")
    args = parser.parse_args()
    if args.audit:
        if not args.manifest_sha256:
            parser.error("audit requires independently captured manifest SHA256")
        print(json.dumps(audit(args.audit, args.manifest_sha256), indent=2))
    else:
        if args.output is None:
            parser.error("--output required")
        run(args.model_dir, args.output)


if __name__ == "__main__":
    main()
