"""Capability screen v1: finite census execution, raw retention and strict raw audit."""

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

from model_path import check_trace, forward
from plan import MATERIAL, ledger as make_ledger, load, preflight
from score import decide, gate1, gate2, gate3, reduce, strict_loads
from vectors import LAYERS, concept_vectors, make_delta, median_norm, zero_delta

PROTOCOL = ROOT / "docs/capability-screen-v1.md"
FROZEN = "Status: frozen before neural inference."
SOURCES = tuple(sorted([p.relative_to(ROOT).as_posix() for p in HERE.glob("*.py")]
                       + ["pilot/syntax/checkpoints.py", "pilot/modeling.py", "pilot/resources.py", "pilot/run.py"]))
INPUTS = (MATERIAL.relative_to(ROOT).as_posix(), PROTOCOL.relative_to(ROOT).as_posix())
PROFILE = {"renderer": "native_chat_template_default_system_generation_prompt", "extraction_renderer": "raw_text_no_special_tokens",
           "use_cache": False, "device": "cpu", "precision": "bfloat16", "attention": "eager", "threads": 4,
           "normalization_precision": "float64", "hook": "forward_pre_hook_on_block_L_plus_1",
           "layers_block_output_zero_indexed": [0, 2], "generation": None, "seed": 1729,
           "deterministic_algorithms": True, "runtime_cap_seconds": 3600}
CALLS = 1016
SCORED = ("answer", "report", "clean", "sham", "marked", "inject", "marked_inject")


def sha(path):
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def write_json(path, value):
    with Path(path).open("xb") as stream:
        stream.write((json.dumps(value, indent=1, allow_nan=False) + "\n").encode())


def exact(left, right):
    return json.dumps(left, sort_keys=True, allow_nan=False) == json.dumps(right, sort_keys=True, allow_nan=False)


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
    return {p.relative_to(output).as_posix(): sha(p) for p in sorted(output.rglob("*"))
            if p.is_file() and p != output / "manifest.json"}


def raw_equal(left, right):
    import torch
    return set(left) == set(right) and all(torch.equal(left[k], right[k]) for k in left)


def groups(layout):
    for key in ("option_token_ids", "letter_token_ids", "digit_token_ids"):
        if key in layout:
            return layout[key]
    raise ValueError("layout has no answer groups")


class State:
    """Deterministic derived quantities that later calls depend on (vectors, scales)."""

    def __init__(self, material):
        self.material = material
        self.extract = {}
        self.vectors = None
        self.scales = None

    def after(self, call, raw):
        g3 = self.material["gate3"]
        if call["kind"] == "extract" and call["repeat_of"] is None:
            self.extract[call["word"]] = raw
            if len(self.extract) == len(g3["concepts"]) + len(g3["baseline_words"]):
                self.vectors = concept_vectors(self.extract, g3["concepts"], g3["baseline_words"])
        if call["kind"] == "clean" and call["set"] == 0 and call["repeat_of"] is None:
            self.scales = {layer: median_norm(raw, layer) for layer in LAYERS}

    def delta(self, call):
        if call["kind"] == "sham":
            return zero_delta()
        if call["kind"] in ("inject", "marked_inject"):
            concept = self.material["gate3"]["sets"][call["set"]]["concept"]
            return make_delta(call["alpha"], self.scales[call["layer"]], self.vectors[(concept, call["layer"])])
        return None

    def record(self):
        return {"scales_by_layer": {str(k): v for k, v in self.scales.items()}}

    def tensors(self):
        return {f"{concept}:L{layer}": v.contiguous() for (concept, layer), v in sorted(self.vectors.items())}


def controls(ledger, observed):
    """Bitwise sham and repeat controls; returns the set of gates they invalidate."""
    invalid, counts = set(), {"sham_exact": 0, "sham_failed": 0, "repeat_exact": 0, "repeat_failed": 0}
    for c in ledger["calls"]:
        if c["kind"] == "sham":
            same = raw_equal({"logits": observed[c["id"]]["logits"]},
                             {"logits": observed[f"g3-set-{c['set']:02d}:clean"]["logits"]})
            counts["sham_exact" if same else "sham_failed"] += 1
            if not same:
                invalid.add(3)
        if c["repeat_of"]:
            same = raw_equal(observed[c["id"]], observed[c["repeat_of"]])
            counts["repeat_exact" if same else "repeat_failed"] += 1
            if not same:
                invalid.add(c["gate"])
    return invalid, counts


def summarize(material, ledger, derived, observed, state):
    invalid, counts = controls(ledger, observed)
    g1, g2, g3 = gate1(material, ledger, derived), gate2(material, ledger, derived), gate3(material, ledger, derived)
    return {"gate1": g1, "gate2": g2, "gate3": g3, "controls": counts, "invalid_gates": sorted(invalid),
            "derived_state": state.record(), "decision": decide(g1, g2, g3, invalid)}


def finish(output, manifest, summary, derived=None):
    if derived is not None:
        write_json(output / "derived.json", derived)
    write_json(output / "summary.json", summary)
    manifest["files"] = file_inventory(output)
    temporary = output / "manifest.completed.pending"
    write_json(temporary, manifest)
    temporary.replace(output / "manifest.json")
    print(json.dumps({"manifest_sha256": sha(output / "manifest.json"), "status": summary["status"],
                      "actual_calls": summary["actual_calls"],
                      "decision": summary.get("result", {}).get("decision")}, indent=1), flush=True)


def execute(reader, material, ledger, layouts, output, guard=None, progress=True):
    """Run every ledger call in order, saving raw tensors before any check or score."""
    state, observed, derived, timings = State(material), {}, {}, []
    for index, c in enumerate(ledger["calls"]):
        delta = state.delta(c)
        started = time.monotonic()
        raw, trace = forward(reader, layouts[c["id"].removesuffix(":repeat")], c, delta)
        timings.append(time.monotonic() - started)
        relative = f"raw/{index:04d}.safetensors"
        save_tensors(output / relative, raw)
        record = {"call_id": c["id"], "raw_path": relative, "raw_sha256": sha(output / relative), "trace": trace,
                  "seconds": timings[-1]}
        with (output / "events.jsonl").open("a", encoding="utf-8", newline="\n") as stream:
            stream.write(json.dumps(record, allow_nan=False) + "\n")
        check_trace(raw, trace, layouts[c["id"].removesuffix(":repeat")], c, delta)
        observed[c["id"]] = raw
        state.after(c, raw)
        if c["kind"] in SCORED:
            derived[c["id"]] = reduce(raw["logits"], groups(layouts[c["id"].removesuffix(":repeat")]))
        if guard is not None:
            guard.check()
        if progress and (index + 1) % 48 == 0:
            print(json.dumps({"completed_calls": index + 1, "of": len(ledger["calls"])}), flush=True)
    return state, observed, derived, timings


def run(model_dir, output):
    if FROZEN not in PROTOCOL.read_text(encoding="utf-8"):
        raise ValueError("protocol is not frozen for inference")
    if output.exists():
        raise ValueError("preserve existing output")
    if subprocess.check_output(["git", "status", "--porcelain"], cwd=ROOT, text=True).strip():
        raise ValueError("clean prospective freeze required")
    from screen_resources import limit_threads, start_guard
    limit_threads()
    guard = start_guard()
    import torch
    from checkpoints import build_signature, make_reader
    torch.set_num_threads(4)
    torch.manual_seed(1729)
    torch.use_deterministic_algorithms(True)
    material = load()
    encoded = preflight(model_dir)
    ledger = encoded["ledger"]
    if len(ledger["calls"]) != CALLS:
        raise ValueError("ledger size changed")
    signature = build_signature(model_dir, "qwen15")
    kind = signature.pop("evidence_kind", "language_model_run")
    signature.update(PROFILE)
    signature["system"] = "tokenizer chat template default"
    signature["executable_sources_sha256"] = {p: sha(ROOT / p) for p in SOURCES}
    signature["input_sources_sha256"] = {p: sha(ROOT / p) for p in INPUTS}
    signature["planned_ledger_sha256"] = hashlib.sha256(json.dumps(ledger, sort_keys=True).encode()).hexdigest()
    manifest = {"schema": "capability-screen-manifest-v1", "signature": signature, "model_dir": str(model_dir),
                "git_commit": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
                "working_tree_dirty": False, "evidence_kind": kind}
    output.mkdir(parents=True)
    for relative in (*SOURCES, *INPUTS):
        path = output / "source-snapshot" / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes((ROOT / relative).read_bytes())
    write_json(output / "manifest.json", manifest)
    write_json(output / "encoded-plan.json", encoded)
    reader = make_reader(model_dir, "qwen15")
    started = time.monotonic()
    state, observed, derived, timings = execute(reader, material, ledger, encoded["layouts"], output, guard)
    save_tensors(output / "vectors.safetensors", state.tensors())
    result = summarize(material, ledger, derived, observed, state)
    finish(output, manifest, {"status": "completed", "actual_calls": CALLS, "maximum_calls": CALLS, "result": result,
                              "elapsed_scoring_seconds": time.monotonic() - started,
                              "mean_call_seconds": sum(timings) / len(timings), "resources": guard.read()}, derived)


def audit(output, trusted_digest, *, allow_fixture=False, reader_check=True):
    from safetensors.torch import load as load_bytes
    import torch
    if sha(output / "manifest.json") != trusted_digest:
        raise ValueError("changed independently trusted manifest")
    manifest = strict_loads((output / "manifest.json").read_text(encoding="utf-8"))
    if manifest["schema"] != "capability-screen-manifest-v1":
        raise ValueError("wrong manifest schema")
    kind = manifest["evidence_kind"]
    if kind not in ("language_model_run", "software_fixture") or (kind == "software_fixture" and not allow_fixture):
        raise ValueError("software fixtures are not language-model evidence")
    signature = manifest["signature"]
    if not exact({k: signature[k] for k in PROFILE}, PROFILE):
        raise ValueError("changed execution profile")
    if kind == "language_model_run":
        from checkpoints import SPECS
        from run import MODEL_FILES
        spec = SPECS["qwen15"]
        if (signature["model"] != spec["model"] or signature["revision"] != spec["revision"]
                or set(signature["model_files_sha256"]) != set(MODEL_FILES)
                or signature["model_files_sha256"]["model.safetensors"] != spec["weights"]):
            raise ValueError("changed pinned model identity")
        for name, digest in signature["model_files_sha256"].items():
            if sha(Path(manifest["model_dir"]) / name) != digest:
                raise ValueError("changed pinned model asset")
    torch.set_num_threads(4)
    torch.use_deterministic_algorithms(True)
    if type(manifest.get("git_commit")) is not str or re.fullmatch("[0-9a-f]{40}", manifest["git_commit"]) is None:
        raise ValueError("invalid full git commit")
    if manifest.get("working_tree_dirty") is not False:
        raise ValueError("run was not recorded clean")
    if set(signature["executable_sources_sha256"]) != set(SOURCES) or set(signature["input_sources_sha256"]) != set(INPUTS):
        raise ValueError("changed source inventory")
    for relative, digest in {**signature["executable_sources_sha256"], **signature["input_sources_sha256"]}.items():
        if sha(ROOT / relative) != digest or sha(output / "source-snapshot" / relative) != digest:
            raise ValueError("changed live or archived source/input")
    if not exact(file_inventory(output), manifest["files"]):
        raise ValueError("incomplete/unlisted/changed artifacts")
    material = load()
    encoded = preflight(Path(manifest["model_dir"]))
    ledger = encoded["ledger"]
    if (not exact(encoded, strict_loads((output / "encoded-plan.json").read_text(encoding="utf-8")))
            or hashlib.sha256(json.dumps(ledger, sort_keys=True).encode()).hexdigest() != signature["planned_ledger_sha256"]):
        raise ValueError("changed prospective plan or tokenizer layout")
    summary = strict_loads((output / "summary.json").read_text(encoding="utf-8"))
    elapsed = summary.get("elapsed_scoring_seconds")
    if type(elapsed) not in (int, float) or not math.isfinite(elapsed) or not 0 <= elapsed < PROFILE["runtime_cap_seconds"]:
        raise ValueError("invalid scoring elapsed time")
    resources = summary.get("resources")
    if kind == "software_fixture":
        if not exact(resources, {"software_fixture_no_resource_measurement": True}):
            raise ValueError("invalid explicit fixture resource metadata")
    elif (type(resources) is not dict or set(resources) != {"minimum_windows_free_bytes", "maximum_working_set_bytes", "maximum_private_bytes"}
          or any(type(v) is not int or v <= 0 for v in resources.values())
          or resources["minimum_windows_free_bytes"] < 4 * 1024 ** 3
          or max(resources["maximum_working_set_bytes"], resources["maximum_private_bytes"]) >= 6 * 1024 ** 3):
        raise ValueError("invalid or out-of-guard real-run resources")
    if summary.get("status") != "completed" or summary.get("actual_calls") != CALLS or summary.get("maximum_calls") != CALLS:
        raise ValueError("invalid terminal status")
    expected_files = {"encoded-plan.json", "events.jsonl", "summary.json", "derived.json", "vectors.safetensors"}
    expected_files.update("source-snapshot/" + p for p in (*SOURCES, *INPUTS))
    expected_files.update(f"raw/{i:04d}.safetensors" for i in range(CALLS))
    if set(manifest["files"]) != expected_files:
        raise ValueError("wrong terminal artifact inventory")
    records = [strict_loads(line) for line in (output / "events.jsonl").read_text(encoding="utf-8").splitlines()]
    if len(records) != CALLS:
        raise ValueError("incorrect event count")
    state, observed, derived, timings = State(material), {}, {}, []
    for index, (record, c) in enumerate(zip(records, ledger["calls"])):
        relative = f"raw/{index:04d}.safetensors"
        if (set(record) != {"call_id", "raw_path", "raw_sha256", "trace", "seconds"} or record["call_id"] != c["id"]
                or record["raw_path"] != relative or record["raw_sha256"] != sha(output / relative)):
            raise ValueError("changed call/raw descriptor")
        if type(record["seconds"]) is not float or not math.isfinite(record["seconds"]) or record["seconds"] < 0:
            raise ValueError("invalid call duration")
        timings.append(record["seconds"])
        raw = load_bytes((output / relative).read_bytes())
        layout = encoded["layouts"][c["id"].removesuffix(":repeat")]
        delta = state.delta(c)
        check_trace(raw, record["trace"], layout, c, delta)
        observed[c["id"]] = raw
        state.after(c, raw)
        if c["kind"] in SCORED:
            derived[c["id"]] = reduce(raw["logits"], groups(layout))
    if summary.get("mean_call_seconds") != sum(timings) / len(timings) or not sum(timings) <= elapsed:
        raise ValueError("call durations inconsistent with summary timing")
    if not raw_equal(state.tensors(), load_bytes((output / "vectors.safetensors").read_bytes())):
        raise ValueError("retained concept vectors differ from raw extraction")
    if not exact(derived, strict_loads((output / "derived.json").read_text(encoding="utf-8"))):
        raise ValueError("derived metrics differ from raw reconstruction")
    if not exact(summarize(material, ledger, derived, observed, state), summary["result"]):
        raise ValueError("changed scientific summary or decision")
    return {"status": summary["status"], "calls": CALLS, "manifest_sha256": trusted_digest, "evidence_kind": kind,
            "decision": summary["result"]["decision"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model-dir", type=Path, default=Path("D:/ic-data/qwen-1.5b-instruct"))
    parser.add_argument("--output", type=Path)
    parser.add_argument("--audit", type=Path)
    parser.add_argument("--manifest-sha256")
    args = parser.parse_args()
    if args.audit:
        if not args.manifest_sha256:
            parser.error("independently captured manifest SHA256 required")
        print(json.dumps(audit(args.audit, args.manifest_sha256), indent=1))
    else:
        if args.output is None:
            parser.error("--output required")
        run(args.model_dir, args.output)


if __name__ == "__main__":
    main()
