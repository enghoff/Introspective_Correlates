"""Software controls for the v1-olmo port: real OLMo 3 architecture (tiny, random), real OLMo tokenizer.

Nothing here is a model result. The tiny model has random weights; it tests hook semantics on the actual
Olmo3 decoder code, the unchanged v1 plan and scorer under the OLMo tokenizer, the full 1,016-call census
path, the strict audit and its rejection of corrupted artefacts.
Run: D:/ic-data/venv-olmo3/Scripts/python.exe -B pilot/screen_olmo/check_screen_olmo.py
"""

import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "screen"), str(HERE.parent)]

import torch

import model_path_olmo
import olmo_profile
from model_path_olmo import forward
from olmo_profile import SPEC, TOKENIZER_FILES
from plan import load, preflight
import run_screen_olmo as runner

TOKENIZER_DIR = Path("D:/ic-data/olmo3-7b-instruct-tokenizer")
TINY = {"hidden": 64, "vocab": SPEC["vocab"], "layers": 4}
PASSED = []


def check(name, condition):
    if not condition:
        raise AssertionError(name)
    PASSED.append(name)


def reject(name, operation, errors=(ValueError, KeyError, TypeError, AssertionError, OSError)):
    try:
        operation()
    except errors:
        PASSED.append(name)
    else:
        raise AssertionError(name + " accepted")


def tiny_model_dir(root):
    from transformers import AutoConfig, AutoModelForCausalLM
    config = AutoConfig.from_pretrained(str(TOKENIZER_DIR), local_files_only=True)
    config.hidden_size, config.intermediate_size = TINY["hidden"], 128
    config.num_hidden_layers, config.num_attention_heads, config.num_key_value_heads = TINY["layers"], 4, 4
    config.layer_types = ["sliding_attention", "sliding_attention", "sliding_attention", "full_attention"]
    torch.manual_seed(7)
    model = AutoModelForCausalLM.from_config(config, torch_dtype=torch.bfloat16, attn_implementation="eager")
    out = Path(root) / "tiny-olmo3"
    model.save_pretrained(str(out))
    for name in TOKENIZER_FILES:
        if name not in ("config.json", "generation_config.json"):
            shutil.copyfile(TOKENIZER_DIR / name, out / name)
    return out


def tiny_reader(model_dir):
    from transformers import AutoModelForCausalLM

    class Reader:
        pass

    reader = Reader()
    reader.device = torch.device("cpu")
    reader.model = AutoModelForCausalLM.from_pretrained(str(model_dir), torch_dtype=torch.bfloat16,
                                                        attn_implementation="eager", local_files_only=True).eval()
    return reader


def hook_controls(reader, material, encoded):
    """Hook semantics on the real Olmo3 decoder: block-output capture, logits path, sham, injection, determinism."""
    ledger, layouts = encoded["ledger"], encoded["layouts"]
    clean = next(c for c in ledger["calls"] if c["kind"] == "clean")
    layout = layouts[clean["id"]]
    raw, trace = forward(reader, layout, clean)
    ids = torch.tensor([layout["input_ids"]])
    with torch.inference_mode():
        full = reader.model(input_ids=ids, use_cache=False, output_hidden_states=True)
    positions = sorted(p for span in layout["sentence_positions"] for p in span)
    check("capture_block0_equals_hidden_states_1", torch.equal(raw["h0"], full.hidden_states[1][0, positions]))
    check("capture_block2_equals_hidden_states_3", torch.equal(raw["h2"], full.hidden_states[3][0, positions]))
    with torch.inference_mode():
        last = reader.model.model(input_ids=ids, use_cache=False).last_hidden_state
        single = reader.model.lm_head(full.hidden_states[-1][0, -1])
    check("final_hidden_is_normed_last_hidden", torch.equal(full.hidden_states[-1], last))
    check("logits_equal_lm_head_of_final_hidden", torch.equal(raw["logits"], single))
    # The full forward applies lm_head to the whole [1, n, hidden] sequence; BF16 accumulation order differs,
    # so equality with it is only to rounding (the screen scores the single-row product, as v1 did).
    check("logits_close_to_full_forward", torch.allclose(raw["logits"].float(), full.logits[0, -1].float(), atol=0.05, rtol=0.02))
    check("clean_hook_counts", trace["hook_calls"] == {"0": 1, "2": 1})
    again, _ = forward(reader, layout, clean)
    check("repeat_bitwise_exact", all(torch.equal(raw[k], again[k]) for k in raw))

    for layer in (0, 2):
        sham = next(c for c in ledger["calls"] if c["kind"] == "sham" and c["layer"] == layer)
        sham_clean = next(c for c in ledger["calls"] if c["kind"] == "clean" and c["set"] == sham["set"])
        r_sham, t_sham = forward(reader, layouts[sham["id"]], sham, torch.zeros(TINY["hidden"], dtype=torch.bfloat16))
        model_path_olmo.check_trace(r_sham, t_sham, layouts[sham["id"]], sham, torch.zeros(TINY["hidden"], dtype=torch.bfloat16))
        r_sc, _ = forward(reader, layouts[sham_clean["id"]], sham_clean)
        check(f"sham_L{layer}_logits_equal_clean", torch.equal(r_sham["logits"], r_sc["logits"]))
        inject = next(c for c in ledger["calls"] if c["kind"] == "inject" and c["layer"] == layer and c["set"] == clean["set"])
        delta = (torch.arange(TINY["hidden"], dtype=torch.float64).remainder(7) - 3).to(torch.bfloat16)
        r_inj, t_inj = forward(reader, layouts[inject["id"]], inject, delta)
        model_path_olmo.check_trace(r_inj, t_inj, layouts[inject["id"]], inject, delta)
        span = layouts[inject["id"]]["sentence_positions"][inject["target"] - 1]
        check(f"inject_L{layer}_changes_exactly_span", t_inj["changed_positions"] == span)
        check(f"inject_L{layer}_moves_logits", not torch.equal(r_inj["logits"], raw["logits"]))
        # Independent reference: add delta to the block output with a forward hook on block L itself.
        def post_hook(_module, _args, output):
            hidden = output[0] if isinstance(output, tuple) else output
            hidden = hidden.clone()
            hidden[0, span] = hidden[0, span] + delta
            return (hidden, *output[1:]) if isinstance(output, tuple) else hidden
        handle = reader.model.model.layers[layer].register_forward_hook(post_hook)
        try:
            with torch.inference_mode():
                hidden_ref = reader.model.model(input_ids=torch.tensor([layouts[inject["id"]]["input_ids"]]), use_cache=False).last_hidden_state
                ref = reader.model.lm_head(hidden_ref[0, -1])
        finally:
            handle.remove()
        check(f"inject_L{layer}_matches_post_hook_reference", torch.equal(r_inj["logits"], ref))
    marked = next(c for c in ledger["calls"] if c["kind"] == "marked")
    r_m, t_m = forward(reader, layouts[marked["id"]], marked)
    check("unhooked_call_has_no_hooks", t_m["hook_calls"] == {} and set(r_m) == {"logits"})
    reject("unhooked_call_rejects_delta", lambda: forward(reader, layouts[marked["id"]], marked,
                                                          torch.zeros(TINY["hidden"], dtype=torch.bfloat16)))
    reject("sham_rejects_nonzero_delta", lambda: forward(reader, layouts[sham["id"]], sham,
                                                         torch.ones(TINY["hidden"], dtype=torch.bfloat16)))


def fixture_run(reader, material, encoded, output, model_dir):
    signature = dict(runner.PROFILE, system="tokenizer chat template default",
                     executable_sources_sha256={p: runner.sha(runner.ROOT / p) for p in runner.SOURCES},
                     input_sources_sha256={p: runner.sha(runner.ROOT / p) for p in runner.INPUTS},
                     planned_ledger_sha256=runner.hashlib.sha256(json.dumps(encoded["ledger"], sort_keys=True).encode()).hexdigest())
    manifest = {"schema": "capability-screen-manifest-v1", "signature": signature, "model_dir": str(model_dir),
                "git_commit": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=runner.ROOT, text=True).strip(),
                "working_tree_dirty": False, "evidence_kind": "software_fixture"}
    output.mkdir(parents=True)
    for relative in (*runner.SOURCES, *runner.INPUTS):
        path = output / "source-snapshot" / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes((runner.ROOT / relative).read_bytes())
    runner.write_json(output / "manifest.json", manifest)
    runner.write_json(output / "encoded-plan.json", encoded)
    state, observed, derived, timings = runner.execute(reader, material, encoded["ledger"], encoded["layouts"], output, progress=False)
    runner.save_tensors(output / "vectors.safetensors", state.tensors())
    result = runner.summarize(material, encoded["ledger"], derived, observed, state)
    runner.finish(output, manifest, {"status": "completed", "actual_calls": runner.CALLS, "maximum_calls": runner.CALLS,
                                     "result": result, "elapsed_scoring_seconds": sum(timings) + 1.0,
                                     "mean_call_seconds": sum(timings) / len(timings),
                                     "resources": {"software_fixture_no_resource_measurement": True}}, derived)
    return runner.sha(output / "manifest.json"), result


def rebind(output):
    manifest = json.loads((output / "manifest.json").read_text(encoding="utf-8"))
    manifest["files"] = runner.file_inventory(output)
    (output / "manifest.json").write_text(json.dumps(manifest, indent=1) + "\n", encoding="utf-8")
    return runner.sha(output / "manifest.json")


def census_controls(reader, material, encoded, root, model_dir):
    output = root / "fixture"
    digest, result = fixture_run(reader, material, encoded, output, model_dir)
    check("census_completed_1016", len((output / "events.jsonl").read_text(encoding="utf-8").splitlines()) == 1016)
    check("census_controls_exact", result["controls"]["sham_failed"] == 0 and result["controls"]["repeat_failed"] == 0
          and result["controls"]["sham_exact"] == 20 and result["controls"]["repeat_exact"] == 4)
    check("census_no_invalid_gates", result["invalid_gates"] == [])
    check("census_uses_olmo_table", result["decision"]["table"] == "capability-screen-v1-olmo")
    audited = runner.audit(output, digest, allow_fixture=True, model_dir_override=model_dir)
    check("fixture_audit_reconstructs", audited["status"] == "completed" and audited["weights_rehashed"] is False)
    reject("fixture_is_not_model_evidence", lambda: runner.audit(output, digest, model_dir_override=model_dir))
    offpod = runner.audit(output, digest, allow_fixture=True, require_weights=False, model_dir_override=model_dir)
    check("fixture_offpod_audit_reconstructs", offpod["status"] == "completed")
    reject("audit_requires_trusted_digest", lambda: runner.audit(output, "0" * 64, allow_fixture=True, model_dir_override=model_dir))

    def corrupt(name, mutate):
        target = root / f"corrupt-{name}"
        shutil.copytree(output, target)
        mutate(target)
        new = rebind(target)
        reject(f"corruption_{name}", lambda: runner.audit(target, new, allow_fixture=True, model_dir_override=model_dir))

    def swap_raw(target):
        a, b = target / "raw/0100.safetensors", target / "raw/0101.safetensors"
        data = a.read_bytes(); a.write_bytes(b.read_bytes()); b.write_bytes(data)

    def edit_summary(target):
        s = json.loads((target / "summary.json").read_text(encoding="utf-8"))
        s["result"]["gate1"]["correct"] += 1
        (target / "summary.json").write_text(json.dumps(s, indent=1) + "\n", encoding="utf-8")

    def edit_seconds(target):
        lines = (target / "events.jsonl").read_text(encoding="utf-8").splitlines()
        record = json.loads(lines[5]); record["seconds"] = record["seconds"] + 0.5
        lines[5] = json.dumps(record)
        (target / "events.jsonl").write_text("\n".join(lines) + "\n", encoding="utf-8")

    def edit_vectors(target):
        from safetensors.torch import load, save
        tensors = load((target / "vectors.safetensors").read_bytes())
        key = sorted(tensors)[0]
        tensors[key] = tensors[key].flip(0).contiguous()
        (target / "vectors.safetensors").write_bytes(save(tensors))

    def edit_resources(target):
        s = json.loads((target / "summary.json").read_text(encoding="utf-8"))
        s["resources"] = {"minimum_host_available_bytes": 1}
        (target / "summary.json").write_text(json.dumps(s, indent=1) + "\n", encoding="utf-8")

    for name, mutate in (("swap_raw", swap_raw), ("summary_count", edit_summary), ("event_seconds", edit_seconds),
                         ("vectors", edit_vectors), ("resources", edit_resources)):
        corrupt(name, mutate)


def sharded_controls(root):
    """The pinned checkpoint is sharded: loading needs the index (review blocker); prove both directions."""
    from transformers import AutoModelForCausalLM
    import olmo_profile
    tiny = AutoModelForCausalLM.from_pretrained(str(root / "tiny-olmo3"), torch_dtype=torch.bfloat16,
                                                attn_implementation="eager", local_files_only=True)
    sharded = root / "tiny-olmo3-sharded"
    tiny.save_pretrained(str(sharded), max_shard_size="5MB")
    shards = sorted(x.name for x in sharded.glob("model-*.safetensors"))
    check("fixture_is_sharded", len(shards) >= 2 and (sharded / "model.safetensors.index.json").exists()
          and not (sharded / "model.safetensors").exists())
    loaded = AutoModelForCausalLM.from_pretrained(str(sharded), torch_dtype=torch.bfloat16,
                                                  attn_implementation="eager", local_files_only=True)
    check("sharded_load_equals_unsharded", all(torch.equal(a, b) for a, b in
                                               zip(tiny.state_dict().values(), loaded.state_dict().values())))
    (sharded / "model.safetensors.index.json").rename(sharded / "index.removed")
    reject("sharded_load_without_index_fails",
           lambda: AutoModelForCausalLM.from_pretrained(str(sharded), local_files_only=True),
           errors=(OSError, ValueError, EnvironmentError))
    check("index_pinned", "model.safetensors.index.json" in SPEC["files"]
          and "model.safetensors.index.json" in olmo_profile.WEIGHT_FILES)
    index = json.loads((TOKENIZER_DIR / "model.safetensors.index.json").read_text(encoding="utf-8"))
    check("pinned_index_references_exactly_pinned_shards",
          sorted(set(index["weight_map"].values())) == sorted(olmo_profile.SHARDS) and len(olmo_profile.SHARDS) == 3)


def decision_controls():
    from decide_olmo import ACTIONS, decide_olmo
    def g(p1=True, fmt=False, p2=True, unc=True, f3=True, a3=True):
        return ({"passes": p1, "format_limited": fmt}, {"passes": p2, "uncertainty_option_qualifies": unc},
                {"format_passes": f3, "access_passes": a3})
    cases = [(g(), set(), "pass"), (g(p1=False), set(), "gate1_fail"), (g(p1=False, fmt=True), set(), "gate1_format_limited"),
             (g(p2=False), set(), "gate2_fail"), (g(p1=False, p2=False), set(), "gate1_fail"),
             (g(), {1}, "invalid"), (g(), {2}, "invalid"), (g(a3=False), set(), "pass"), (g(), {3}, "pass")]
    for (g1, g2, g3), invalid, key in cases:
        d = decide_olmo(g1, g2, g3, invalid)
        check(f"decide_olmo_{key}_{sorted(invalid)}_{g3['access_passes']}", d["next_action"] == ACTIONS[key]
              and d["table"] == "capability-screen-v1-olmo")
    check("decide_olmo_never_escalates_or_names_1p5b", not any("larger_checkpoint" in a or "1p5b" in a for a in ACTIONS.values()))
    check("decide_olmo_paid_actions_are_requests", all("request_owner_approval" in a or a.startswith("reassess") for a in ACTIONS.values()))


def guard_controls(root):
    import pod_guard
    values = {"host_available": 8 * pod_guard.GIB, "process_peak_rss": 1, "gpu_free": 4 * pod_guard.GIB, "gpu_max_allocated": 1}
    now = [0.0]
    guard = pod_guard.PodGuard(measure=lambda: dict(values), clock=lambda: now[0])
    guard.check()
    check("guard_ok_within_limits", guard.read()["minimum_gpu_free_bytes"] == 4 * pod_guard.GIB)
    for reason, change in (("gpu_memory_floor", {"gpu_free": pod_guard.GIB - 1}),
                           ("host_memory_floor", {"host_available": 2 * pod_guard.GIB - 1})):
        g = pod_guard.PodGuard(measure=lambda c=change: dict(values, **c), clock=lambda: 0.0)
        try:
            g.check()
        except pod_guard.ResourceLimit as error:
            check(f"guard_classifies_{reason}", error.reason == reason)
    late = pod_guard.PodGuard(measure=lambda: dict(values), clock=lambda: now[0])
    now[0] = 3600.0
    try:
        late.check()
    except pod_guard.ResourceLimit as error:
        check("guard_classifies_runtime_cap", error.reason == "runtime_cap")
    def broken():
        raise RuntimeError("CUDA error: device lost")
    faulty = pod_guard.PodGuard(measure=broken, clock=lambda: 0.0)
    reject("guard_measurement_failure_is_fault", faulty.check, errors=(pod_guard.GuardFault,))
    for name, g, expected_code, expected_file in (
            ("resource", pod_guard.PodGuard(measure=lambda: dict(values, gpu_free=0), clock=lambda: 0.0), 75, "resource-stop.json"),
            ("fault", pod_guard.PodGuard(measure=broken, clock=lambda: 0.0), 70, "guard-fault.json")):
        record_dir = root / f"guard-{name}"
        record_dir.mkdir()
        g.record_dir = record_dir
        codes = []
        g.watch(exit=codes.append, interval=0, sleep=lambda _s: None)
        check(f"watcher_{name}_exit_{expected_code}", codes == [expected_code] and (record_dir / expected_file).exists())
        sync_dir = root / f"guard-sync-{name}"
        sync_dir.mkdir()
        g.record_dir = sync_dir
        try:
            g.check()
        except (pod_guard.ResourceLimit, pod_guard.GuardFault) as error:
            check(f"synchronous_{name}_same_code", g.stop_record(error) == expected_code and (sync_dir / expected_file).exists())


def tolerance_controls():
    tol = 1e-9
    check("close_exact_mode_is_exact", runner.close({"margins": [1.0]}, {"margins": [1.0]}, 0.0)
          and not runner.close({"margins": [1.0]}, {"margins": [1.0 + 1e-15]}, 0.0))
    for field in sorted(runner.TOLERATED_FIELDS):
        check(f"close_tolerates_{field}", runner.close({field: [0.5, 0.25]}, {field: [0.5 + 5e-10, 0.25]}, tol)
              and runner.close({"x": {field: 0.5}}, {"x": {field: 0.5 - 5e-10}}, tol))
        check(f"close_bounds_{field}", not runner.close({field: 0.5}, {field: 0.5 + 2e-9}, tol))
    for field in ("permutation_p", "set_bootstrap_95", "scales_by_layer", "elapsed_scoring_seconds", "other"):
        check(f"close_exact_for_{field}", not runner.close({field: [0.5]}, {field: [0.5 + 5e-10]}, tol))
    check("close_counts_exact_offpod", not runner.close({"n": 41}, {"n": 42}, tol) and not runner.close({"b": True}, {"b": False}, tol))
    check("close_strings_exact_offpod", not runner.close({"s": "fail"}, {"s": "pass"}, tol))

    class S:
        pass
    state = S()
    state.vectors = {("c", 0): torch.tensor([1.0, 0.0], dtype=torch.float64)}
    state.scales = {0: 10.0}
    kept = {"c:L0": torch.tensor([1.0, 1e-13], dtype=torch.float64)}
    runner.adopt_retained(state, kept, {"0": 10.0 * (1 + 1e-13)})
    check("adopt_retained_replays_pod_values", torch.equal(state.vectors[("c", 0)], kept["c:L0"])
          and state.scales == {0: 10.0 * (1 + 1e-13)})
    bad = S()
    bad.vectors = {("c", 0): torch.tensor([1.0, 0.0], dtype=torch.float64)}
    bad.scales = None
    reject("adopt_retained_bounds_vectors", lambda: runner.adopt_retained(bad, {"c:L0": torch.tensor([1.0, 1e-9], dtype=torch.float64)}, {}))
    worse = S()
    worse.vectors, worse.scales = None, {0: 10.0}
    reject("adopt_retained_bounds_scales", lambda: runner.adopt_retained(worse, {}, {"0": 10.0 * (1 + 1e-9)}))


def guarded_controls(root):
    """run()'s guard section: record destination and one classification before the first measurement."""
    import pod_guard
    values = {"host_available": 8 * pod_guard.GIB, "process_peak_rss": 1, "gpu_free": 4 * pod_guard.GIB, "gpu_max_allocated": 1}
    cases = (("initial_breach", lambda: dict(values, host_available=1), 75, "resource-stop.json"),
             ("initial_fault", lambda: (_ for _ in ()).throw(OSError("no /proc")), 70, "guard-fault.json"))
    for name, measure, code, record in cases:
        out = root / f"guarded-{name}"
        guard = pod_guard.PodGuard(measure=measure, clock=lambda: 0.0)
        ran, codes = [], []
        runner.guarded(guard, out, lambda: ran.append(1), watch=False, exit=codes.append)
        check(f"guarded_{name}_classified", codes == [code] and (out / record).exists() and not ran)
    state = {"v": dict(values)}
    out = root / "guarded-body-breach"
    guard = pod_guard.PodGuard(measure=lambda: dict(state["v"]), clock=lambda: 0.0)
    codes = []
    def body():
        state["v"]["gpu_free"] = 0
        guard.check()
    runner.guarded(guard, out, body, watch=False, exit=codes.append)
    check("guarded_breach_during_body_classified", codes == [75] and json.loads((out / "resource-stop.json").read_text(
        encoding="utf-8"))["reason"] == "gpu_memory_floor")
    reject("guarded_refuses_existing_output", lambda: runner.guarded(guard, out, lambda: None, watch=False),
           errors=(FileExistsError,))


def canonical_controls(root):
    head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=runner.ROOT, text=True).strip()
    crlf = any(b"\r\n" in (runner.ROOT / r).read_bytes() for r in (*runner.SOURCES, *runner.INPUTS))
    if crlf:
        reject("crlf_checkout_is_not_canonical", lambda: runner.canonical_checkout(head))
    clone = root / "canonical"
    subprocess.run(["git", "clone", "-q", "-c", "core.autocrlf=false", str(runner.ROOT), str(clone)], check=True)
    probe = ("import sys; sys.path[:0]=['pilot/screen_olmo','pilot/screen','pilot']; import run_screen_olmo as r; "
             f"r.canonical_checkout('{head}'); print('canonical')")
    result = subprocess.run([sys.executable, "-B", "-c", probe], cwd=clone, capture_output=True, text=True)
    committed_has_check = b"def canonical_checkout" in subprocess.check_output(
        ["git", "show", "HEAD:pilot/screen_olmo/run_screen_olmo.py"], cwd=runner.ROOT)
    if committed_has_check:
        check("lf_clone_is_canonical", result.stdout.strip().endswith("canonical"))


def preflight_logic_controls(reader, model_dir):
    import cuda_preflight
    from transformers import AutoTokenizer
    tokenizer = AutoTokenizer.from_pretrained(str(model_dir), local_files_only=True)
    result = cuda_preflight.preflight(reader, tokenizer)
    check("cuda_preflight_logic_passes_on_cpu_fixture", result["passes"] and result["tokens"] == cuda_preflight.TARGET_TOKENS)
    check("cuda_preflight_uses_no_screen_material", cuda_preflight.SENTENCE not in json.dumps(load()))


def identity_controls():
    check("tokenizer_files_match_pin", runner.model_files(TOKENIZER_DIR, require_weights=False) ==
          {n: SPEC["files"][n] for n in SPEC["files"] if n not in olmo_profile.WEIGHT_FILES})
    reject("weights_required_on_pod", lambda: runner.model_files(TOKENIZER_DIR, require_weights=True))
    check("sources_cover_reused_v1_modules", {"pilot/screen/plan.py", "pilot/screen/score.py"} <= set(runner.SOURCES))
    check("inputs_bind_both_protocols", {"docs/capability-screen-v1.md", "docs/capability-screen-v1-olmo.md"} <= set(runner.INPUTS))
    check("profile_device_cuda", runner.PROFILE["device"] == "cuda" and runner.PROFILE["layers_block_output_zero_indexed"] == [0, 2])


def main():
    material = load()
    identity_controls()
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        model_dir = tiny_model_dir(root)
        model_path_olmo.configure(TINY)
        encoded = preflight(model_dir)
        check("plan_encodes_1016_calls", len(encoded["ledger"]["calls"]) == 1016)
        check("olmo_tokens_149919", encoded["input_tokens"] == 149919)
        reader = tiny_reader(model_dir)
        torch.manual_seed(1729)
        torch.use_deterministic_algorithms(True)
        hook_controls(reader, material, encoded)
        census_controls(reader, material, encoded, root, model_dir)
        sharded_controls(root)
        decision_controls()
        guard_controls(root)
        tolerance_controls()
        guarded_controls(root)
        canonical_controls(root)
        preflight_logic_controls(reader, model_dir)
    print(json.dumps({"passed": len(PASSED), "controls": PASSED}, indent=1))


if __name__ == "__main__":
    main()
