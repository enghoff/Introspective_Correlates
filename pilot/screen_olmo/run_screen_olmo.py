"""Capability screen v1-olmo: v1's census, raw retention and strict audit, ported to OLMo 3 7B Instruct on one CUDA GPU.

Plan, material and scoring are imported unchanged from pilot/screen (plan.py, score.py). Differences from
run_screen_v1.py are confined to: model identity and reader, device and determinism settings, the pod guard,
resource validation, and an audit option for re-auditing off the pod without the 14.6 GB of weights.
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
sys.path[:0] = [str(HERE), str(PILOT / "screen"), str(PILOT)]

from model_path_olmo import check_trace, forward
from plan import MATERIAL, ledger as make_ledger, load, preflight
from score import gate1, gate2, gate3, reduce, strict_loads
from vectors_olmo import LAYERS, concept_vectors, make_delta, median_norm, zero_delta
from olmo_profile import ADDENDUM, OFFPOD_FP64_TOLERANCE_NATS, PROFILE, SHARDS, SPEC, WEIGHT_FILES
from decide_olmo import decide_olmo

PROTOCOL = ROOT / "docs/capability-screen-v1-olmo.md"
V1_PROTOCOL = ROOT / "docs/capability-screen-v1.md"
FROZEN = "Status: frozen before neural inference."
SOURCES = tuple(sorted([p.relative_to(ROOT).as_posix() for p in HERE.glob("*.py") if not p.name.startswith("check_")]
                       + ["pilot/screen/plan.py", "pilot/screen/score.py"]))
INPUTS = (MATERIAL.relative_to(ROOT).as_posix(), V1_PROTOCOL.relative_to(ROOT).as_posix(),
          PROTOCOL.relative_to(ROOT).as_posix())
RESOURCE_KEYS = {"minimum_host_available_bytes", "maximum_process_rss_bytes", "minimum_gpu_free_bytes",
                 "maximum_gpu_allocated_bytes"}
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
            "derived_state": state.record(), "decision": decide_olmo(g1, g2, g3, invalid)}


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


def model_files(model_dir, require_weights=True):
    """Digests of the pinned model files; weights may be skipped only for an off-pod re-audit."""
    names = [n for n in SPEC["files"] if require_weights or n not in WEIGHT_FILES]
    found = {name: sha(Path(model_dir) / name) for name in names}
    if any(found[name] != SPEC["files"][name] for name in names):
        raise ValueError("changed pinned model asset")
    if require_weights:
        index = json.loads((Path(model_dir) / "model.safetensors.index.json").read_text(encoding="utf-8"))
        if sorted(set(index["weight_map"].values())) != sorted(SHARDS):
            raise ValueError("shard index does not reference exactly the pinned shards")
    return found


def build_signature(model_dir):
    from importlib import metadata
    import platform
    import torch
    return {"model": SPEC["model"], "revision": SPEC["revision"], "model_files_sha256": model_files(model_dir),
            "device_name": torch.cuda.get_device_name(0), "torch_cuda": torch.version.cuda,
            "cudnn": torch.backends.cudnn.version(), "platform": platform.platform(), "python": sys.version,
            "packages": {d.metadata["Name"]: d.version for d in metadata.distributions()}}


def make_reader(model_dir, device="cuda"):
    import torch
    from transformers import AutoModelForCausalLM

    class Reader:
        pass

    reader = Reader()
    reader.device = torch.device(device)
    reader.model = AutoModelForCausalLM.from_pretrained(
        str(model_dir), torch_dtype=torch.bfloat16, attn_implementation="eager", local_files_only=True,
        trust_remote_code=False, use_safetensors=True).to(reader.device).eval()
    config = reader.model.config
    if (config.model_type != SPEC["model_type"] or len(reader.model.model.layers) != SPEC["layers"]
            or config.hidden_size != SPEC["hidden"] or reader.model.lm_head.out_features != SPEC["vocab"]):
        raise ValueError("Checkpoint architecture differs from its frozen profile")
    return reader


def guarded(guard, output, body, *, watch=True, exit=sys.exit):
    """Run `body` under the guard with one classification for every stop.

    The record destination exists before the first measurement, so an initial breach, a breach during preflight or
    hashing, and a breach found by the watcher all leave resource-stop.json (exit 75) or guard-fault.json (exit 70)."""
    import threading
    from pod_guard import GuardFault, ResourceLimit
    output.mkdir(parents=True)
    guard.record_dir = output
    try:
        guard.check()
        if watch:
            threading.Thread(target=guard.watch, daemon=True).start()
        return body()
    except (ResourceLimit, GuardFault) as error:
        print(json.dumps({"guard_stop": type(error).__name__, "detail": str(error)}), flush=True)
        exit(guard.stop_record(error))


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
        signature = build_signature(model_dir)
        signature.update(PROFILE)
        signature["system"] = "tokenizer chat template default"
        signature["executable_sources_sha256"] = {p: sha(ROOT / p) for p in SOURCES}
        signature["input_sources_sha256"] = {p: sha(ROOT / p) for p in INPUTS}
        signature["planned_ledger_sha256"] = hashlib.sha256(json.dumps(ledger, sort_keys=True).encode()).hexdigest()
        manifest = {"schema": "capability-screen-manifest-v1", "signature": signature, "model_dir": str(model_dir),
                    "git_commit": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
                    "working_tree_dirty": False, "evidence_kind": "language_model_run"}
        for relative in (*SOURCES, *INPUTS):
            path = output / "source-snapshot" / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes((ROOT / relative).read_bytes())
        write_json(output / "manifest.json", manifest)
        write_json(output / "encoded-plan.json", encoded)
        reader = make_reader(model_dir)
        guard.check()
        started = time.monotonic()
        state, observed, derived, timings = execute(reader, material, ledger, encoded["layouts"], output, guard)
        guard.check()
        return manifest, material, ledger, state, observed, derived, timings, time.monotonic() - started

    manifest, material, ledger, state, observed, derived, timings, elapsed = guarded(guard, output, body)
    save_tensors(output / "vectors.safetensors", state.tensors())
    result = summarize(material, ledger, derived, observed, state)
    finish(output, manifest, {"status": "completed", "actual_calls": CALLS, "maximum_calls": CALLS, "result": result,
                              "elapsed_scoring_seconds": elapsed,
                              "mean_call_seconds": sum(timings) / len(timings), "resources": guard.read()}, derived)


def canonical_checkout(commit):
    """The live checkout must be the recorded commit with working-file bytes equal to the committed blobs.

    A Windows checkout with core.autocrlf=true rewrites line endings; audit off the pod from a clone made with
    `git clone -c core.autocrlf=false` at the recorded commit."""
    head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    if head != commit:
        raise ValueError(f"audit checkout is at {head}, run was at {commit}")
    for relative in (*SOURCES, *INPUTS):
        blob = subprocess.check_output(["git", "cat-file", "blob", f"{commit}:{relative}"], cwd=ROOT)
        if hashlib.sha256(blob).hexdigest() != sha(ROOT / relative):
            raise ValueError(f"non-canonical working file {relative}: use a core.autocrlf=false clone")


# Off-pod only. Fields computed by CPU FP64 log-sum-exp reductions of retained BF16 logits, and quantities made
# from them by fixed arithmetic. Measured on the retained Qwen v1 logits (936 calls; 1, 2, 3, 8 vs 4 threads): at most
# 7.2e-15 in these fields, no answer changed. The worst-case summation bound for 100,278 terms is about 1.1e-11.
# Everything else (counts, answers, flags, permutation p, bootstrap bounds, strings) stays exact.
TOLERATED_FIELDS = {"option_logp", "mass", "normalization_residual_nats", "margins", "order_averaged_margin",
                    "scores", "mean_target_logp_shift_nats"}
VECTOR_TOLERANCE = 1e-12
SCALE_RELATIVE_TOLERANCE = 1e-12


def close(left, right, tolerance, field=None):
    """Exact structural equality; with tolerance > 0, floats under TOLERATED_FIELDS may differ by <= tolerance."""
    if tolerance == 0.0:
        return exact(left, right)
    if type(left) is float and type(right) is float:
        if field in TOLERATED_FIELDS:
            return math.isfinite(left) and math.isfinite(right) and abs(left - right) <= tolerance
        return exact(left, right)
    if type(left) is not type(right):
        return False
    if isinstance(left, dict):
        return set(left) == set(right) and all(close(left[k], right[k], tolerance, k) for k in left)
    if isinstance(left, list):
        return len(left) == len(right) and all(close(a, b, tolerance, field) for a, b in zip(left, right))
    return left == right


def adopt_retained(state, retained_vectors, recorded_scales):
    """Off-pod: accept recomputed vectors/scales only within tight bounds, then replay with the pod's exact values."""
    if state.vectors is not None and not getattr(state, "adopted_vectors", False):
        for (concept, layer), vector in state.vectors.items():
            kept = retained_vectors[f"{concept}:L{layer}"]
            if kept.dtype != vector.dtype or kept.shape != vector.shape or float((kept - vector).abs().max()) > VECTOR_TOLERANCE:
                raise ValueError("recomputed concept vector differs from retained beyond tolerance")
        state.vectors = {(c, l): retained_vectors[f"{c}:L{l}"] for (c, l) in state.vectors}
        state.adopted_vectors = True
    if state.scales is not None and not getattr(state, "adopted_scales", False):
        recorded = {int(k): v for k, v in recorded_scales.items()}
        if set(recorded) != set(state.scales) or any(
                abs(state.scales[k] - recorded[k]) > SCALE_RELATIVE_TOLERANCE * abs(recorded[k]) for k in recorded):
            raise ValueError("recomputed scale differs from recorded beyond tolerance")
        state.scales = recorded
        state.adopted_scales = True


def audit(output, trusted_digest, *, allow_fixture=False, require_weights=True, model_dir_override=None):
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
    model_dir = Path(model_dir_override) if model_dir_override else Path(manifest["model_dir"])
    if kind == "language_model_run":
        if (signature["model"] != SPEC["model"] or signature["revision"] != SPEC["revision"]
                or not exact(signature["model_files_sha256"], SPEC["files"])):
            raise ValueError("changed pinned model identity")
        model_files(model_dir, require_weights)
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
        if sha(ROOT / relative) != digest or sha(output / "source-snapshot" / relative) != digest:
            raise ValueError("changed live or archived source/input")
    if not exact(file_inventory(output), manifest["files"]):
        raise ValueError("incomplete/unlisted/changed artifacts")
    material = load()
    encoded = preflight(model_dir)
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
    elif (type(resources) is not dict or set(resources) != RESOURCE_KEYS
          or any(type(v) is not int or v <= 0 for v in resources.values())
          or resources["minimum_host_available_bytes"] < 2 * 1024 ** 3
          or resources["minimum_gpu_free_bytes"] < 1024 ** 3):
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
    tolerance = 0.0 if require_weights else OFFPOD_FP64_TOLERANCE_NATS
    retained_vectors = load_bytes((output / "vectors.safetensors").read_bytes())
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
        if tolerance:
            adopt_retained(state, retained_vectors, summary["result"]["derived_state"]["scales_by_layer"])
        if c["kind"] in SCORED:
            derived[c["id"]] = reduce(raw["logits"], groups(layout))
    if summary.get("mean_call_seconds") != sum(timings) / len(timings) or not sum(timings) <= elapsed:
        raise ValueError("call durations inconsistent with summary timing")
    if not raw_equal(state.tensors(), load_bytes((output / "vectors.safetensors").read_bytes())):
        raise ValueError("retained concept vectors differ from raw extraction")
    if not close(derived, strict_loads((output / "derived.json").read_text(encoding="utf-8")), tolerance):
        raise ValueError("derived metrics differ from raw reconstruction")
    if not close(summarize(material, ledger, derived, observed, state), summary["result"], tolerance):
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
