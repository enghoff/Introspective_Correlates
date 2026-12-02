"""Graded explicit-history report contrast v1 on OLMo 3 7B Instruct: one census of 978 calls on one CUDA GPU.

A copy of pilot/report_redesign/run_redesign.py with the plan, material, scores, inputs and schema changed, and
sense-verification calls scored over their option words.

Execution is v1-olmo's (pilot/screen_olmo/run_screen_olmo.py): the same pinned checkpoint, reader, deterministic
CUDA settings, pod guard, raw retention before any check, and strict audit. Its helpers are imported unchanged.
Differences: the plan, material and scores are this study's (plan_graded.py, score_graded.py); there is no
gate 1 or gate 3, so there are no hooks, vectors or shams; the computational controls are two bitwise repeats.
"""

import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import re
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
PILOT = HERE.parent
ROOT = PILOT.parent
sys.path[:0] = [str(HERE), str(PILOT / "screen_olmo"), str(PILOT / "screen"), str(PILOT)]

from model_path_olmo import check_trace, forward  # noqa: E402
from olmo_profile import ADDENDUM, OFFPOD_FP64_TOLERANCE_NATS, PROFILE, SPEC  # noqa: E402
from plan_graded import CALLS, MATERIAL, REDESIGN_MATERIAL, REGISTRY, V1_MATERIAL, load, preflight  # noqa: E402
import run_screen_olmo as base  # noqa: E402
from score import reduce, strict_loads  # noqa: E402
from score_graded import summarize_scores  # noqa: E402

PROTOCOL = ROOT / "docs/graded-contrast-v1.md"
FROZEN = "Status: frozen before neural inference."
SOURCES = tuple(sorted(
    [p.relative_to(ROOT).as_posix() for p in HERE.glob("*.py") if not p.name.startswith("check_")]
    + [p.relative_to(ROOT).as_posix() for p in (PILOT / "screen_olmo").glob("*.py") if not p.name.startswith("check_")]
    + ["pilot/screen/plan.py", "pilot/screen/score.py"]))
INPUTS = tuple(p.relative_to(ROOT).as_posix() for p in (
    MATERIAL, REDESIGN_MATERIAL, V1_MATERIAL, REGISTRY, PROTOCOL, ROOT / "docs/family-registry-v1.md",
    ROOT / "docs/report-route-reassessment-v1.md", ROOT / "docs/capability-screen-v1-olmo.md"))
RESOURCE_KEYS = base.RESOURCE_KEYS
SCHEMA = "graded-contrast-manifest-v1"


def forward_kind(call):
    """The model path knows report and answer calls: format controls are report-shaped, verification calls answers."""
    return dict(call, kind="answer" if call["kind"] == "verify" else "report")


def controls(ledger, observed):
    invalid, counts = set(), {"repeat_exact": 0, "repeat_failed": 0}
    for c in ledger["calls"]:
        if c["repeat_of"]:
            same = base.raw_equal(observed[c["id"]], observed[c["repeat_of"]])
            counts["repeat_exact" if same else "repeat_failed"] += 1
            if not same:
                invalid.add("repeat")
    return invalid, counts


def summarize(material, ledger, derived, observed):
    invalid, counts = controls(ledger, observed)
    result = summarize_scores(material, ledger, derived, invalid)
    result.update({"controls": counts, "invalid": sorted(invalid)})
    return result


def execute(reader, ledger, layouts, output, guard=None, progress=True):
    """Run every ledger call in order, saving raw tensors before any check or score."""
    observed, derived, timings = {}, {}, []
    for index, c in enumerate(ledger["calls"]):
        layout = layouts[c["id"].removesuffix(":repeat")]
        started = time.monotonic()
        raw, trace = forward(reader, layout, forward_kind(c))
        timings.append(time.monotonic() - started)
        relative = f"raw/{index:04d}.safetensors"
        base.save_tensors(output / relative, raw)
        record = {"call_id": c["id"], "raw_path": relative, "raw_sha256": base.sha(output / relative), "trace": trace,
                  "seconds": timings[-1]}
        with (output / "events.jsonl").open("a", encoding="utf-8", newline="\n") as stream:
            stream.write(json.dumps(record, allow_nan=False) + "\n")
        check_trace(raw, trace, layout, forward_kind(c))
        observed[c["id"]] = raw
        derived[c["id"]] = reduce(raw["logits"], base.groups(layout))
        if guard is not None:
            guard.check()
        if progress and (index + 1) % 163 == 0:
            print(json.dumps({"completed_calls": index + 1, "of": len(ledger["calls"])}), flush=True)
    return observed, derived, timings


def run(model_dir, output):
    if FROZEN not in PROTOCOL.read_text(encoding="utf-8"):
        raise ValueError("protocol is not frozen for inference")
    if ADDENDUM is not None and FROZEN not in (ROOT / ADDENDUM).read_text(encoding="utf-8"):
        raise ValueError("the selected checkpoint's execution addendum is not frozen for inference")
    if output.exists():
        raise ValueError("preserve existing output")
    if subprocess.check_output(["git", "status", "--porcelain"], cwd=ROOT, text=True).strip():
        raise ValueError("clean prospective freeze required")
    from pod_guard import PodGuard, limit_threads
    limit_threads()
    import torch
    torch.set_num_threads(PROFILE["cpu_threads"])
    if os.environ.get("CUBLAS_WORKSPACE_CONFIG") != PROFILE["cublas_workspace_config"] or not torch.cuda.is_available():
        raise ValueError("deterministic CUDA environment required")
    torch.manual_seed(1729)
    torch.cuda.manual_seed_all(1729)
    torch.use_deterministic_algorithms(True)
    torch.backends.cudnn.benchmark = False
    guard = PodGuard()

    def body():
        material = load()
        encoded = preflight(model_dir)
        ledger = encoded["ledger"]
        if len(ledger["calls"]) != CALLS:
            raise ValueError("ledger size changed")
        signature = base.build_signature(model_dir)
        signature.update(PROFILE)
        signature["system"] = "tokenizer chat template default"
        signature["executable_sources_sha256"] = {p: base.sha(ROOT / p) for p in SOURCES}
        signature["input_sources_sha256"] = {p: base.sha(ROOT / p) for p in INPUTS}
        signature["planned_ledger_sha256"] = hashlib.sha256(json.dumps(ledger, sort_keys=True).encode()).hexdigest()
        manifest = {"schema": SCHEMA, "signature": signature, "model_dir": str(model_dir),
                    "git_commit": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
                    "working_tree_dirty": False, "evidence_kind": "language_model_run"}
        for relative in (*SOURCES, *INPUTS):
            path = output / "source-snapshot" / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes((ROOT / relative).read_bytes())
        base.write_json(output / "manifest.json", manifest)
        base.write_json(output / "encoded-plan.json", encoded)
        reader = base.make_reader(model_dir)
        guard.check()
        started = time.monotonic()
        observed, derived, timings = execute(reader, ledger, encoded["layouts"], output, guard)
        guard.check()
        return manifest, material, ledger, observed, derived, timings, time.monotonic() - started

    manifest, material, ledger, observed, derived, timings, elapsed = base.guarded(guard, output, body)
    result = summarize(material, ledger, derived, observed)
    base.finish(output, manifest, {"status": "completed", "actual_calls": CALLS, "maximum_calls": CALLS,
                                   "result": result, "elapsed_scoring_seconds": elapsed,
                                   "mean_call_seconds": sum(timings) / len(timings), "resources": guard.read()}, derived)


def canonical_checkout(commit):
    """As v1-olmo: the live checkout must be the recorded commit with working bytes equal to committed blobs."""
    head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    if head != commit:
        raise ValueError(f"audit checkout is at {head}, run was at {commit}")
    for relative in (*SOURCES, *INPUTS):
        blob = subprocess.check_output(["git", "cat-file", "blob", f"{commit}:{relative}"], cwd=ROOT)
        if hashlib.sha256(blob).hexdigest() != base.sha(ROOT / relative):
            raise ValueError(f"non-canonical working file {relative}: use a core.autocrlf=false clone")


def audit(output, trusted_digest, *, allow_fixture=False, require_weights=True, model_dir_override=None):
    from safetensors.torch import load as load_bytes
    import torch
    if base.sha(output / "manifest.json") != trusted_digest:
        raise ValueError("changed independently trusted manifest")
    manifest = strict_loads((output / "manifest.json").read_text(encoding="utf-8"))
    if manifest["schema"] != SCHEMA:
        raise ValueError("wrong manifest schema")
    kind = manifest["evidence_kind"]
    if kind not in ("language_model_run", "software_fixture") or (kind == "software_fixture" and not allow_fixture):
        raise ValueError("software fixtures are not language-model evidence")
    signature = manifest["signature"]
    if not base.exact({k: signature[k] for k in PROFILE}, PROFILE):
        raise ValueError("changed execution profile")
    model_dir = Path(model_dir_override) if model_dir_override else Path(manifest["model_dir"])
    if kind == "language_model_run":
        if (signature["model"] != SPEC["model"] or signature["revision"] != SPEC["revision"]
                or not base.exact(signature["model_files_sha256"], SPEC["files"])):
            raise ValueError("changed pinned model identity")
        base.model_files(model_dir, require_weights)
    torch.set_num_threads(PROFILE["cpu_threads"])
    torch.use_deterministic_algorithms(True)
    if type(manifest.get("git_commit")) is not str or re.fullmatch("[0-9a-f]{40}", manifest["git_commit"]) is None:
        raise ValueError("invalid full git commit")
    if manifest.get("working_tree_dirty") is not False:
        raise ValueError("run was not recorded clean")
    if set(signature["executable_sources_sha256"]) != set(SOURCES) or set(signature["input_sources_sha256"]) != set(INPUTS):
        raise ValueError("changed source inventory")
    if kind == "language_model_run":
        canonical_checkout(manifest["git_commit"])
    for relative, digest in {**signature["executable_sources_sha256"], **signature["input_sources_sha256"]}.items():
        if base.sha(ROOT / relative) != digest or base.sha(output / "source-snapshot" / relative) != digest:
            raise ValueError("changed live or archived source/input")
    if not base.exact(base.file_inventory(output), manifest["files"]):
        raise ValueError("incomplete/unlisted/changed artifacts")
    material = load()
    encoded = preflight(model_dir)
    ledger = encoded["ledger"]
    if (not base.exact(encoded, strict_loads((output / "encoded-plan.json").read_text(encoding="utf-8")))
            or hashlib.sha256(json.dumps(ledger, sort_keys=True).encode()).hexdigest() != signature["planned_ledger_sha256"]):
        raise ValueError("changed prospective plan or tokenizer layout")
    summary = strict_loads((output / "summary.json").read_text(encoding="utf-8"))
    elapsed = summary.get("elapsed_scoring_seconds")
    if type(elapsed) not in (int, float) or not math.isfinite(elapsed) or not 0 <= elapsed < PROFILE["runtime_cap_seconds"]:
        raise ValueError("invalid scoring elapsed time")
    resources = summary.get("resources")
    if kind == "software_fixture":
        if not base.exact(resources, {"software_fixture_no_resource_measurement": True}):
            raise ValueError("invalid explicit fixture resource metadata")
    elif (type(resources) is not dict or set(resources) != RESOURCE_KEYS
          or any(type(v) is not int or v <= 0 for v in resources.values())
          or resources["minimum_host_available_bytes"] < 2 * 1024 ** 3
          or resources["minimum_gpu_free_bytes"] < 1024 ** 3):
        raise ValueError("invalid or out-of-guard real-run resources")
    if summary.get("status") != "completed" or summary.get("actual_calls") != CALLS or summary.get("maximum_calls") != CALLS:
        raise ValueError("invalid terminal status")
    expected_files = {"encoded-plan.json", "events.jsonl", "summary.json", "derived.json"}
    expected_files.update("source-snapshot/" + p for p in (*SOURCES, *INPUTS))
    expected_files.update(f"raw/{i:04d}.safetensors" for i in range(CALLS))
    if set(manifest["files"]) != expected_files:
        raise ValueError("wrong terminal artifact inventory")
    records = [strict_loads(line) for line in (output / "events.jsonl").read_text(encoding="utf-8").splitlines()]
    if len(records) != CALLS:
        raise ValueError("incorrect event count")
    tolerance = 0.0 if require_weights else OFFPOD_FP64_TOLERANCE_NATS
    observed, derived, timings = {}, {}, []
    for index, (record, c) in enumerate(zip(records, ledger["calls"])):
        relative = f"raw/{index:04d}.safetensors"
        if (set(record) != {"call_id", "raw_path", "raw_sha256", "trace", "seconds"} or record["call_id"] != c["id"]
                or record["raw_path"] != relative or record["raw_sha256"] != base.sha(output / relative)):
            raise ValueError("changed call/raw descriptor")
        if type(record["seconds"]) is not float or not math.isfinite(record["seconds"]) or record["seconds"] < 0:
            raise ValueError("invalid call duration")
        timings.append(record["seconds"])
        raw = load_bytes((output / relative).read_bytes())
        layout = encoded["layouts"][c["id"].removesuffix(":repeat")]
        check_trace(raw, record["trace"], layout, forward_kind(c))
        observed[c["id"]] = raw
        derived[c["id"]] = reduce(raw["logits"], base.groups(layout))
    if summary.get("mean_call_seconds") != sum(timings) / len(timings) or not sum(timings) <= elapsed:
        raise ValueError("call durations inconsistent with summary timing")
    if not base.close(derived, strict_loads((output / "derived.json").read_text(encoding="utf-8")), tolerance):
        raise ValueError("derived metrics differ from raw reconstruction")
    if not base.close(summarize(material, ledger, derived, observed), summary["result"], tolerance):
        raise ValueError("changed scientific summary or decision")
    return {"status": summary["status"], "calls": CALLS, "manifest_sha256": trusted_digest, "evidence_kind": kind,
            "weights_rehashed": bool(require_weights) and kind == "language_model_run",
            "decision": summary["result"]["decision"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model-dir", type=Path, default=Path("/workspace/olmo-3-7b-instruct"))
    parser.add_argument("--weights-absent", action="store_true",
                        help="off-pod re-audit: verify tokenizer/config digests and all raw outputs, not the weights")
    parser.add_argument("--output", type=Path)
    parser.add_argument("--audit", type=Path)
    parser.add_argument("--manifest-sha256")
    args = parser.parse_args()
    if args.audit:
        if not args.manifest_sha256:
            parser.error("independently captured manifest SHA256 required")
        print(json.dumps(audit(args.audit, args.manifest_sha256, require_weights=not args.weights_absent,
                               model_dir_override=args.model_dir), indent=1))
    else:
        if args.output is None:
            parser.error("--output required")
        run(args.model_dir, args.output)


if __name__ == "__main__":
    main()
