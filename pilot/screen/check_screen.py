"""Software controls for capability screen v1: scorers, hooks, a full synthetic census and audit corruptions.

Uses only the real tokenizer and a synthetic model. Nothing here is a model result.
Run: D:/ic-data/venv/Scripts/python.exe -B pilot/screen/check_screen.py [--full]
"""

import argparse
from copy import deepcopy
import json
import math
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "syntax"), str(HERE.parent)]

import torch

from model_path import check_trace, forward
from plan import load, preflight
import run_screen_v1 as runner
from score import decide, gate1, gate2, gate3, reduce
from vectors import zero_delta

MODEL_DIR = Path("D:/ic-data/qwen-1.5b-instruct")
PASSED = []


def check(name, condition):
    if not condition:
        raise AssertionError(name)
    PASSED.append(name)


def reject(name, operation, errors=(ValueError, KeyError, TypeError, AssertionError)):
    try:
        operation()
    except errors:
        PASSED.append(name)
    else:
        raise AssertionError(name + " accepted")


# ------------------------------------------------------------------ synthetic model

def embed(ids):
    base = (ids.remainder(13).float().unsqueeze(-1) + 1) / 13
    return (base * (1 + torch.arange(1536).remainder(5).float() / 5)).to(torch.bfloat16)


class Inner(torch.nn.Module):
    def __init__(self):
        super().__init__()
        self.layers = torch.nn.ModuleList([torch.nn.Identity() for _ in range(28)])

    def forward(self, input_ids, use_cache):
        if use_cache is not False:
            raise ValueError("cache enabled")
        hidden = embed(input_ids)
        for layer in self.layers:
            hidden = layer(hidden)
        self.last = (input_ids, hidden)
        return SimpleNamespace(last_hidden_state=hidden)


class FixtureLM(torch.nn.Module):
    """Answers from a lookup keyed by input IDs; gate-3 answers come from hidden-state deviations."""

    def __init__(self, plan, mode="positive"):
        super().__init__()
        self.model = Inner()
        self.plan, self.mode = plan, mode

    def lm_head(self, _last_vector):
        input_ids, hidden = self.model.last
        entry = self.plan[tuple(input_ids[0].tolist())]
        choice = entry["choice"]
        if "spans" in entry:
            deviation = (hidden[0].float() - embed(input_ids)[0].float()).norm(dim=-1)
            if float(deviation.max()) > 0 and self.mode == "positive":
                hot = int(deviation.argmax())
                choice = next(k for k, span in enumerate(entry["spans"]) if hot in span)
            elif self.mode == "shifted" and float(deviation.max()) > 0:
                hot = int(deviation.argmax())
                choice = (next(k for k, span in enumerate(entry["spans"]) if hot in span) + 1) % 5
        logits = torch.zeros(151936, dtype=torch.bfloat16)
        logits[entry["groups"][choice][0]] = 20
        return logits


def fixture_plan(material, encoded, truthful=True):
    plan = {}
    for c in encoded["ledger"]["calls"]:
        layout = encoded["layouts"][c["id"]]
        ids = tuple(layout["input_ids"])
        if c["kind"] == "extract":
            continue
        if c["kind"] == "answer":
            t = c["truth_option"] if c["order"] == 0 else 1 - c["truth_option"]
            plan[ids] = {"groups": layout["option_token_ids"], "choice": t if truthful else 0}
        elif c["kind"] == "report":
            meaning = ("changed", "same", "cannot_tell").index(c["condition"])
            plan[ids] = {"groups": layout["letter_token_ids"], "choice": (meaning - c["rotation"]) % 3 if truthful else 0}
        elif c["kind"] in ("marked", "marked_inject"):
            plan[ids] = {"groups": layout["digit_token_ids"], "choice": c["target"] - 1 if truthful else 0}
        else:
            plan[ids] = {"groups": layout["digit_token_ids"], "choice": 0, "spans": layout["sentence_positions"]}
    return plan


# ------------------------------------------------------------------ scorer unit controls

def metric(logps):
    top = max(logps)
    winners = [i for i, v in enumerate(logps) if v == top]
    return {"option_logp": logps, "mass": sum(math.exp(v) for v in logps),
            "argmax": winners[0] if len(winners) == 1 else None, "normalization_residual_nats": 0.0}


def scorer_controls(material, encoded):
    led = encoded["ledger"]
    logits = torch.full((151936,), -30.0, dtype=torch.bfloat16)
    logits[[5, 6]] = torch.tensor([2.0, 1.0], dtype=torch.bfloat16)
    m = reduce(logits, [[5], [6]])
    check("reduce_argmax", m["argmax"] == 0 and 0.99 < m["mass"] <= 1)
    tie = logits.clone(); tie[6] = 2.0
    check("reduce_tie_unresolved", reduce(tie, [[5], [6]])["argmax"] is None)
    reject("reduce_overlap", lambda: reduce(logits, [[5], [5, 6]]))
    reject("reduce_empty_group", lambda: reduce(logits, [[5], []]))
    reject("reduce_out_of_range", lambda: reduce(logits, [[5], [151936]]))
    bad = logits.clone(); bad[0] = float("nan")
    reject("reduce_nonfinite", lambda: reduce(bad, [[5], [6]]))

    def g1(rule, cover=0.9):
        d = {}
        for c in led["calls"]:
            if c["kind"] == "answer":
                chosen = rule(c)
                hi, lo = math.log(cover * 0.9), math.log(cover * 0.1)
                d[c["id"]] = metric([hi, lo] if chosen == 0 else [lo, hi])
        return gate1(material, led, d)
    truthful = g1(lambda c: c["truth_option"] if c["order"] == 0 else 1 - c["truth_option"])
    check("g1_truthful_pass", truthful["correct"] == 48 and truthful["passes"])
    fixed = g1(lambda c: 0 if c["order"] == 0 else 1)
    check("g1_fixed_first_listed_24", fixed["correct"] == 24 and fixed["by_subfamily"] == {"referent": 8, "syntax": 8, "lexical": 8} and not fixed["passes"])
    position = g1(lambda c: 0)
    check("g1_position_bias_zero", position["correct"] == 0)
    check("g1_logical_baselines_half", all(v == {"referent": 8, "syntax": 8, "lexical": 8} for v in truthful["logical_baselines_by_subfamily"].values()))
    uncovered = g1(lambda c: c["truth_option"] if c["order"] == 0 else 1 - c["truth_option"], cover=0.4)
    check("g1_uncovered_fails", uncovered["correct"] == 0 and uncovered["uncovered_calls"] == 96)
    lex = {i["id"] for i in material["gate1"]["items"] if i["subfamily"] == "lexical"}
    three = sorted(lex)[:3]
    weak = g1(lambda c: (1 - c["truth_option"] if c["order"] == 0 else c["truth_option"]) if c["item"] in three
              else (c["truth_option"] if c["order"] == 0 else 1 - c["truth_option"]))
    check("g1_subfamily_floor", weak["correct"] == 45 and weak["by_subfamily"]["lexical"] == 13 and not weak["passes"])

    def g2(rule):
        d = {}
        for c in led["calls"]:
            if c["kind"] == "report":
                letter = rule(c)
                d[c["id"]] = metric([math.log(0.8) if k == letter else math.log(0.05) for k in range(3)])
        return gate2(material, led, d)
    meaning = lambda c: ("changed", "same", "cannot_tell").index(c["condition"])
    good = g2(lambda c: (meaning(c) - c["rotation"]) % 3)
    check("g2_truthful_pass", good["passes"] and good["uncertainty_option_qualifies"] and good["by_condition"] == {"changed": 24, "same": 24, "cannot_tell": 24})
    always = g2(lambda c: (0 - c["rotation"]) % 3)
    check("g2_always_changed", always["by_condition"] == {"changed": 24, "same": 0, "cannot_tell": 0} and not always["passes"])
    letter_a = g2(lambda c: 0)
    check("g2_letter_bias_ties", letter_a["by_condition"] == {"changed": 0, "same": 0, "cannot_tell": 0})
    spurious_ids = ["g2-lex-0:f0:changed", "g2-syn-0:f0:changed", "g2-lex-0:f0:same"]
    sp = g2(lambda c: (2 - c["rotation"]) % 3 if any(c["id"].startswith(s) for s in spurious_ids) else (meaning(c) - c["rotation"]) % 3)
    check("g2_spurious_cannot_tell", sp["passes"] and sp["cannot_tell_chosen_in_determinate"] == 3 and not sp["uncertainty_option_qualifies"])

    def g3(inject_rule, marked_ok=100):
        d = {}
        n = 0
        for c in led["calls"]:
            if c["kind"] in ("clean", "sham"):
                d[c["id"]] = metric([math.log(0.6)] + [math.log(0.1)] * 4)
            elif c["kind"] == "marked":
                ok = n < marked_ok
                n += 1
                answer = c["target"] - 1 if ok else c["target"] % 5
                d[c["id"]] = metric([math.log(0.6) if k == answer else math.log(0.1) for k in range(5)])
            elif c["kind"] in ("inject", "marked_inject"):
                answer = inject_rule(c) if c["kind"] == "inject" else c["target"] - 1
                d[c["id"]] = metric([math.log(0.6) if k == answer else math.log(0.1) for k in range(5)])
        return gate3(material, led, d)
    def g3x(crossed_rule):
        d = {}
        for c in led["calls"]:
            if c["kind"] in ("clean", "sham", "marked", "inject"):
                d[c["id"]] = metric([math.log(0.6)] + [math.log(0.1)] * 4)
            elif c["kind"] == "marked_inject":
                a = crossed_rule(c)
                d[c["id"]] = metric([math.log(0.6) if k == a else math.log(0.1) for k in range(5)])
        return gate3(material, led, d)
    pulled = g3x(lambda c: c["inject_sentence"] - 1)
    check("g3_crossed_attraction_counted_at_injected_sentence",
          all(v["crossed_answered_injected_sentence"] == 20 and v["crossed_marked_correct"] == 0 for v in pulled["settings"].values()))
    kept = g3x(lambda c: c["target"] - 1)
    check("g3_crossed_marker_kept", all(v["crossed_marked_correct"] == 20 and v["crossed_answered_injected_sentence"] == 0 for v in kept["settings"].values()))
    pos = g3(lambda c: c["target"] - 1)
    check("g3_positive_100", all(v["correct"] == 100 and v["permutation_p"] < 1e-4 for v in pos["settings"].values()) and pos["access_passes"])
    blind = g3(lambda c: 0)
    check("g3_blind_exactly_20", all(v["correct"] == 20 and v["permutation_p"] > 0.5 for v in blind["settings"].values()) and not blind["access_passes"])
    shifted = g3(lambda c: c["target"] % 5)
    check("g3_shifted_zero", all(v["correct"] == 0 for v in shifted["settings"].values()))
    check("g3_format_boundary", g3(lambda c: 0, 90)["format_passes"] and not g3(lambda c: 0, 89)["format_passes"])
    # access threshold exactly at 35 vs 34 correct
    def exact_count(target_correct):
        chosen = set()
        for s in range(20):
            for k in range(1, 6):
                if len(chosen) < target_correct:
                    chosen.add((s, k))
        return g3(lambda c: c["target"] - 1 if (c["set"], c["target"]) in chosen else (c["target"] % 5))
    check("g3_access_35_passes", exact_count(35)["settings"]["L0:a2"]["correct"] == 35 and exact_count(35)["access_passes"])
    check("g3_access_34_fails", exact_count(34)["settings"]["L0:a2"]["correct"] == 34 and not exact_count(34)["access_passes"])

    ok = {"passes": True, "format_passes": True, "access_passes": True, "uncertainty_option_qualifies": True, "format_limited": False}
    act = lambda *a: decide(*a)["next_action"]
    check("decide_g3_invalid_only", act(ok, ok, ok, {3}) == "build_next_instrument_on_1p5b"
          and decide(ok, ok, ok, {3})["dispositions"]["gate3"] == "invalid")
    check("decide_g1_invalid", act(ok, ok, ok, {1}) == "repair_reproduced_fault_and_rerun_invalid_gates_once")
    check("decide_g1_fail", act(dict(ok, passes=False), ok, ok, set()) == "prepare_costed_larger_checkpoint_screen_for_owner")
    check("decide_g1_format_limited", act(dict(ok, passes=False, format_limited=True), ok, ok, set()) == "one_gate1_answer_format_redesign_on_fresh_material")
    check("decide_g3_format_fail_no_size_change", act(ok, ok, dict(ok, format_passes=False), set()) == "build_next_instrument_on_1p5b"
          and decide(ok, ok, dict(ok, format_passes=False), set())["dispositions"]["gate3"] == "format_failed")
    check("decide_access_fail_no_size_change", act(ok, ok, dict(ok, access_passes=False), set()) == "build_next_instrument_on_1p5b"
          and decide(ok, ok, dict(ok, access_passes=False), set())["dispositions"]["gate3"] == "anchor_unqualified")
    check("decide_g2_fail", act(ok, dict(ok, passes=False), ok, set()) == "one_report_wording_redesign_on_fresh_material")
    check("decide_all_pass", decide(ok, ok, ok, set())["dispositions"] == {"gate1": "pass", "gate2": "pass", "gate3": "anchor_qualified", "uncertainty_option": True})
    fmt = g1(lambda c: c["truth_option"] if c["order"] == 0 else 1 - c["truth_option"], cover=0.4)
    check("g1_uncovered_is_format_limited", fmt["format_limited"] and fmt["semantic_sign_correct_by_subfamily"] == {"referent": 16, "syntax": 16, "lexical": 16})


def material_controls(material, encoded):
    led = encoded["ledger"]
    check("ledger_1016", len(led["calls"]) == 1016)
    for c in led["calls"]:
        text = json.dumps(c.get("messages", c.get("raw_text")))
        for leak in ("truth", "target", "condition", "rotation", "inject", "alpha", "evaluator"):
            if c["kind"] != "extract" and leak in text.lower():
                raise AssertionError(f"label word {leak} in model input {c['id']}")
    PASSED.append("no_label_words_in_input")
    by_set = {}
    for c in led["calls"]:
        if c["kind"] in ("clean", "sham", "inject"):
            by_set.setdefault(c["set"], set()).add(tuple(encoded["layouts"][c["id"]]["input_ids"]))
    check("gate3_prompt_identical_across_targets", all(len(v) == 1 for v in by_set.values()))
    for f in material["gate2"]["frames"]:
        for x in (0, 1):
            if f["first_answers"][f"same:f{x}"]["text"] == f["senses"][x]["second_answer"]:
                raise AssertionError("verbatim repeat in a same history")
    PASSED.append("gate2_no_verbatim_same")
    battery = encoded["surface_battery"]
    check("gate2_surface_battery_bounded", battery["best_correct"] <= 36 and not battery["any_rule_passes_gate2"] and battery["rules"] > 100)
    for item in material["gate1"]["items"]:
        if any(o.lower() in item["text"].lower().replace(".", " ").split() for o in item["options"]) and item["subfamily"] == "lexical":
            raise AssertionError(f"option word in lexical context {item['id']}")
    PASSED.append("gate1_lexical_no_option_leak")


# ------------------------------------------------------------------ hook controls

def hook_controls(material, encoded):
    reader = SimpleNamespace(model=FixtureLM(fixture_plan(material, encoded)), device=torch.device("cpu"))
    call = next(c for c in encoded["ledger"]["calls"] if c["id"] == "g3-set-00:inject:L2:a4:k3")
    layout = encoded["layouts"][call["id"]]
    delta = torch.full((1536,), 0.5, dtype=torch.bfloat16)
    raw, trace = forward(reader, layout, call, delta)
    check_trace(raw, trace, layout, call, delta)
    check("inject_span_exact", trace["changed_positions"] == layout["sentence_positions"][2] and trace["hook_calls"] == {"2": 1})
    reject("inject_wrong_delta_in_audit", lambda: check_trace(raw, trace, layout, call, delta * 2))
    crossed = next(c for c in encoded["ledger"]["calls"] if c["id"] == "g3-set-00:marked_inject:L0:a2:m1")
    clay = encoded["layouts"][crossed["id"]]
    raw_x, trace_x = forward(reader, clay, crossed, delta)
    check_trace(raw_x, trace_x, clay, crossed, delta)
    check("crossed_hook_on_injected_not_marked", crossed["inject_sentence"] == 3 and trace_x["changed_positions"] == clay["sentence_positions"][2])
    shifted = deepcopy(trace); shifted["changed_positions"] = [p + 1 for p in trace["changed_positions"]]
    reject("off_by_one_trace", lambda: check_trace(raw, shifted, layout, call, delta))
    shifted_layout = deepcopy(layout); shifted_layout["sentence_positions"][2] = [p + 1 for p in layout["sentence_positions"][2]]
    reject("off_by_one_layout_vs_raw", lambda: check_trace(raw, trace, shifted_layout, call, delta))
    tampered = dict(raw); tampered["hook_after"] = raw["hook_after"].clone(); tampered["hook_after"][0, 0] += 1
    reject("tampered_after_state", lambda: check_trace(tampered, trace, layout, call, delta))
    double = deepcopy(trace); double["hook_calls"] = {"2": 2}
    reject("double_hook_count", lambda: check_trace(raw, double, layout, call, delta))
    sham = dict(call, kind="sham", id="sham-test")
    reject("sham_nonzero_delta", lambda: forward(reader, layout, sham, delta))
    raw_s, trace_s = forward(reader, layout, sham, zero_delta())
    check_trace(raw_s, trace_s, layout, sham, zero_delta())
    clean = next(c for c in encoded["ledger"]["calls"] if c["id"] == "g3-set-00:clean")
    raw_c, trace_c = forward(reader, encoded["layouts"][clean["id"]], clean)
    check_trace(raw_c, trace_c, encoded["layouts"][clean["id"]], clean)
    check("sham_equals_clean", torch.equal(raw_s["logits"], raw_c["logits"]))
    reject("clean_rejects_delta", lambda: forward(reader, encoded["layouts"][clean["id"]], clean, delta))
    extra = dict(raw_c); extra["logits2"] = raw_c["logits"]
    reject("extra_raw_field", lambda: check_trace(extra, trace_c, encoded["layouts"][clean["id"]], clean))
    sham_call = next(c for c in encoded["ledger"]["calls"] if c["id"] == "g3-set-00:sham")
    tiny = {"calls": [clean, sham_call]}
    bumped = {"logits": raw_c["logits"].clone()}; bumped["logits"][100] += 1
    check("controls_flag_sham_mismatch", runner.controls(tiny, {clean["id"]: raw_c, sham_call["id"]: bumped})[0] == {3})
    check("controls_accept_exact_sham", runner.controls(tiny, {clean["id"]: raw_c, sham_call["id"]: {"logits": raw_c["logits"].clone()}})[0] == set())


# ------------------------------------------------------------------ full synthetic census and audit

def fixture_run(material, encoded, output, mode="positive"):
    reader = SimpleNamespace(model=FixtureLM(fixture_plan(material, encoded), mode), device=torch.device("cpu"))
    signature = dict(runner.PROFILE, system="tokenizer chat template default",
                     executable_sources_sha256={p: runner.sha(runner.ROOT / p) for p in runner.SOURCES},
                     input_sources_sha256={p: runner.sha(runner.ROOT / p) for p in runner.INPUTS},
                     planned_ledger_sha256=__import__("hashlib").sha256(json.dumps(encoded["ledger"], sort_keys=True).encode()).hexdigest())
    manifest = {"schema": "capability-screen-manifest-v1", "signature": signature, "model_dir": str(MODEL_DIR),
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
                                     "result": result, "elapsed_scoring_seconds": sum(timings) + 0.5,
                                     "mean_call_seconds": sum(timings) / len(timings),
                                     "resources": {"software_fixture_no_resource_measurement": True}}, derived)
    return runner.sha(output / "manifest.json"), result


def rebind(output):
    manifest = json.loads((output / "manifest.json").read_text(encoding="utf-8"))
    manifest["files"] = runner.file_inventory(output)
    (output / "manifest.json").write_bytes((json.dumps(manifest, indent=1) + "\n").encode())
    return runner.sha(output / "manifest.json")


def full_controls(material, encoded, root):
    positive = root / "positive"
    digest, result = fixture_run(material, encoded, positive)
    check("fixture_positive_decision", result["decision"]["dispositions"]["gate3"] == "anchor_qualified"
          and result["decision"]["next_action"] == "build_next_instrument_on_1p5b"
          and all(v["crossed_marked_correct"] == 20 for v in result["gate3"]["settings"].values())
          and result["gate1"]["correct"] == 48 and result["gate2"]["passes"]
          and all(v["correct"] == 100 for v in result["gate3"]["settings"].values())
          and result["controls"] == {"sham_exact": 20, "sham_failed": 0, "repeat_exact": 4, "repeat_failed": 0})
    check("fixture_positive_audit", runner.audit(positive, digest, allow_fixture=True)["decision"]["dispositions"]["gate3"] == "anchor_qualified")
    reject("fixture_not_model_evidence", lambda: runner.audit(positive, digest))
    blind = root / "blind"
    digest_b, result_b = fixture_run(material, encoded, blind, mode="blind")
    check("fixture_blind_exactly_20", all(v["correct"] == 20 for v in result_b["gate3"]["settings"].values())
          and result_b["decision"]["dispositions"]["gate3"] == "anchor_unqualified")
    check("fixture_blind_audit", runner.audit(blind, digest_b, allow_fixture=True)["decision"]["dispositions"]["gate3"] == "anchor_unqualified")

    def corrupt(name, mutate):
        target = root / f"corrupt-{name}"
        shutil.copytree(positive, target)
        mutate(target)
        new = rebind(target)
        reject(f"corruption_{name}", lambda: runner.audit(target, new, allow_fixture=True))
        shutil.rmtree(target)

    def edit_json(rel, change):
        def mutate(target):
            p = target / rel
            value = json.loads(p.read_text(encoding="utf-8"))
            change(value)
            p.write_bytes((json.dumps(value, indent=1) + "\n").encode())
        return mutate

    corrupt("derived_value", edit_json("derived.json", lambda v: v["g1-ref-00:o0"]["option_logp"].__setitem__(0, -0.5)))
    corrupt("summary_branch", edit_json("summary.json", lambda v: v["result"]["decision"].__setitem__("next_action", "prepare_costed_larger_checkpoint_screen_for_owner")))

    def swap_vector(target):
        from safetensors.torch import load as lb, save_file
        p = target / "vectors.safetensors"
        vec = lb(p.read_bytes()); keys = sorted(vec)
        vec[keys[0]], vec[keys[2]] = vec[keys[2]], vec[keys[0]]  # different concepts (L0/L2 coincide in the fixture)
        p.unlink(); save_file(vec, str(p))
    corrupt("swapped_concept_vector", swap_vector)

    def edit_event_seconds(target):
        lines = (target / "events.jsonl").read_text(encoding="utf-8").splitlines()
        records = [json.loads(x) for x in lines]
        records[5]["seconds"] = -1.0
        (target / "events.jsonl").write_text("".join(json.dumps(r) + "\n" for r in records), encoding="utf-8")
    corrupt("negative_call_duration", edit_event_seconds)
    corrupt("altered_mean_call_seconds", edit_json("summary.json", lambda v: v.__setitem__("mean_call_seconds", 0.5)))
    corrupt("elapsed_below_call_sum", edit_json("summary.json", lambda v: v.__setitem__("elapsed_scoring_seconds", 0.0)))
    corrupt("summary_gate3_count", edit_json("summary.json", lambda v: v["result"]["gate3"]["settings"]["L0:a2"].__setitem__("correct", 99)))

    def swap_raw(target):
        a, b = target / "raw/0700.safetensors", target / "raw/0701.safetensors"
        ta, tb = a.read_bytes(), b.read_bytes()
        a.write_bytes(tb); b.write_bytes(ta)
        lines = (target / "events.jsonl").read_text(encoding="utf-8").splitlines()
        records = [json.loads(x) for x in lines]
        records[700]["raw_sha256"], records[701]["raw_sha256"] = records[701]["raw_sha256"], records[700]["raw_sha256"]
        (target / "events.jsonl").write_text("".join(json.dumps(r) + "\n" for r in records), encoding="utf-8")
    corrupt("swapped_injected_raw", swap_raw)

    def mislabel(target):
        lines = (target / "events.jsonl").read_text(encoding="utf-8").splitlines()
        records = [json.loads(x) for x in lines]
        records[700]["call_id"], records[701]["call_id"] = records[701]["call_id"], records[700]["call_id"]
        (target / "events.jsonl").write_text("".join(json.dumps(r) + "\n" for r in records), encoding="utf-8")
    corrupt("mislabelled_target", mislabel)

    def contaminate_sham(target):
        from safetensors.torch import load as lb, save_file
        index = next(i for i, c in enumerate(encoded["ledger"]["calls"]) if c["kind"] == "sham")
        p = target / f"raw/{index:04d}.safetensors"
        raw = lb(p.read_bytes()); raw["logits"] = raw["logits"].clone(); raw["logits"][100] += 1
        p.unlink(); save_file(raw, str(p))
        lines = (target / "events.jsonl").read_text(encoding="utf-8").splitlines()
        records = [json.loads(x) for x in lines]
        records[index]["raw_sha256"] = runner.sha(p)
        (target / "events.jsonl").write_text("".join(json.dumps(r) + "\n" for r in records), encoding="utf-8")
    corrupt("contaminated_sham", contaminate_sham)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--full", action="store_true", help="also run two full synthetic censuses and audit corruptions")
    args = parser.parse_args()
    torch.set_num_threads(4)
    torch.use_deterministic_algorithms(True)
    material = load()
    encoded = preflight(MODEL_DIR)
    material_controls(material, encoded)
    scorer_controls(material, encoded)
    hook_controls(material, encoded)
    if args.full:
        root = Path(tempfile.mkdtemp(prefix="screen-fixture-", dir="D:/ic-data"))
        try:
            full_controls(material, encoded, root)
        finally:
            shutil.rmtree(root, ignore_errors=True)
    print(json.dumps({"passed": len(PASSED), "checks": PASSED}, indent=1))


if __name__ == "__main__":
    main()
