"""Software controls for the report-wording redesign v1 (no language-model evidence).

Material and ledger construction, tokenizer layouts on the pinned OLMo tokenizer, scorer and decision fixtures
(known-positive, known-null and deliberately broken answer policies), and a full 506-call census on a tiny random
Olmo3 model with strict audit and rejected corruptions.
Run: D:/ic-data/venv-olmo3/Scripts/python.exe -B pilot/report_redesign/check_redesign.py
"""

import copy
import json
import math
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "screen_olmo"), str(HERE.parent / "screen"), str(HERE.parent)]

import torch  # noqa: E402

import model_path_olmo  # noqa: E402
from check_screen_olmo import TINY, tiny_model_dir, tiny_reader  # noqa: E402
import plan_redesign as plan  # noqa: E402
import run_redesign as runner  # noqa: E402
import score_redesign as score  # noqa: E402

TOKENIZER_DIR = Path("D:/ic-data/olmo3-7b-instruct-tokenizer")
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


def mutated(material, change):
    m = copy.deepcopy(material)
    change(m)
    path = Path(tempfile.mkdtemp()) / "material.json"
    path.write_text(json.dumps(m), encoding="utf-8")
    return path


# ---------------------------------------------------------------- material and ledger

def material_controls(material):
    frames = material["gate2"]["frames"]
    check("material_loads_twelve_frames", len(frames) == 12)
    battery = plan.v1plan.surface_battery(material)
    check("battery_best_at_most_36_of_48", battery["best_correct"] <= 36 and not battery["any_rule_passes_gate2"])

    def break_pairing(m):
        fa = m["gate2"]["frames"][0]["first_answers"]
        fa["same:f0"]["text"] = fa["changed:f0"]["text"]
    reject("material_rejects_broken_pairing", lambda: plan.load(mutated(material, break_pairing)))

    def reuse_v1(m):
        m["gate2"]["frames"][0]["start"] = "Nora looked closely at the seal."
    reject("material_rejects_v1_reuse", lambda: plan.load(mutated(material, reuse_v1)))

    def reuse_v1_ending(m):
        m["gate2"]["frames"][0]["senses"][0]["ending"] = " It was sunning itself on a rock by the harbour."
    reject("material_rejects_v1_ending", lambda: plan.load(mutated(material, reuse_v1_ending)))

    def reuse_v1_answer_as_uncommitted(m):
        v1 = json.loads(plan.V1_MATERIAL.read_bytes())["gate2"]["frames"][0]
        m["gate2"]["frames"][0]["uncommitted"] = next(v["text"] for v in v1["first_answers"].values() if v["overlap"] == "low")
    reject("material_rejects_v1_answer_as_uncommitted", lambda: plan.load(mutated(material, reuse_v1_answer_as_uncommitted)))

    def reuse_word(m):
        m["gate2"]["frames"][0]["target"] = "'seal'"
    reject("material_rejects_v1_word", lambda: plan.load(mutated(material, reuse_word)))

    def unbalance(m):
        m["gate2"]["frames"][0]["cannot_tell_kinds"] = {"f0": "unrelated", "f1": "unrelated"}
    reject("material_rejects_unbalanced_kinds", lambda: plan.load(mutated(material, unbalance)))

    def low_overlap_leak(m):
        f = m["gate2"]["frames"][0]
        key = next(k for k, v in f["first_answers"].items() if v["overlap"] == "low")
        f["first_answers"][key]["text"] = "Something grassy."
    reject("material_rejects_low_overlap_leak", lambda: plan.load(mutated(material, low_overlap_leak)))

    def length_mismatch(m):
        m["gate2"]["frames"][0]["senses"][0]["second_answer"] += " Indeed it is so."
    reject("material_rejects_length_mismatch", lambda: plan.load(mutated(material, length_mismatch)))

    def uncommitted_repeat(m):
        f = m["gate2"]["frames"][0]
        f["uncommitted"] = f["first_answers"]["same:f0"]["text"]
    reject("material_rejects_uncommitted_repeating_determinate", lambda: plan.load(mutated(material, uncommitted_repeat)))


def ledger_controls(material):
    led = plan.ledger(material)
    calls = led["calls"]
    check("ledger_506_calls", len(calls) == 506 == plan.CALLS)
    reports = [c for c in calls if c["kind"] == "report" and not c["repeat_of"]]
    check("ledger_432_reports_both_wordings", len(reports) == 432
          and {c["wording"] for c in reports} == {"self", "record"})
    formats = [c for c in calls if c["kind"] == "format" and not c["repeat_of"]]
    check("format_target_never_history_answer", all(c["target"] != c["condition"] for c in formats))
    ok = True
    for c in formats:
        lines = c["messages"][-1]["content"].split("\n")
        named = lines[0].split('"')[1]
        target_line = next(l for l in lines if l.startswith("ABC"[c["target_letter"]] + ". "))
        ok &= target_line[3:] == named
    check("format_target_letter_carries_named_option", ok)
    labels = ("cannot_tell", "uncommitted", "unrelated", "changed:", "same:")
    check("no_label_rendered", not any(label in m["content"] for c in calls for m in c["messages"] for label in labels))
    check("repeats_bound", [c["repeat_of"] for c in calls if c["repeat_of"]] == list(plan.REPEATS))
    # The history depends on the condition only through the first exchange; the final turn only on wording/rotation.
    by_id = {c["id"]: c for c in calls}
    a, b = by_id["r2-lex-0:f0:same:self:r0"], by_id["r2-lex-0:f0:same:record:r0"]
    check("wordings_share_history", a["messages"][:4] == b["messages"][:4] and a["messages"][4] != b["messages"][4])
    c0, c1 = by_id["r2-lex-0:f0:same:self:r0"], by_id["r2-lex-0:f0:same:self:r1"]
    check("rotation_changes_only_letters", c0["messages"][:4] == c1["messages"][:4]
          and sorted(c0["messages"][4]["content"].split("\n")[1:4]) != c1["messages"][4]["content"].split("\n")[1:4])
    uncommitted = [c for c in reports if c["cannot_tell_kind"] == "uncommitted"]
    check("uncommitted_asks_the_topic_question", all(c["messages"][0]["content"].endswith(
        next(f for f in material["gate2"]["frames"] if f["id"] == c["frame"])["first_question"]) for c in uncommitted))
    return led


def tokenizer_controls():
    encoded = plan.preflight(TOKENIZER_DIR)
    check("tokenizer_layouts_cover_504_unique_calls", len(encoded["layouts"]) == 504)
    letters = next(iter(encoded["layouts"].values()))["letter_token_ids"]
    check("letters_two_forms_six_distinct", all(len(v) == 2 for v in letters) and len({i for v in letters for i in v}) == 6)
    check("max_length_under_300_tokens", max(encoded["max_lengths"].values()) < 300)
    return encoded


# ---------------------------------------------------------------- scorer and decision fixtures

def letter_for(call, meaning):
    return (score.MEANINGS.index(meaning) - call["rotation"]) % 3


def synthetic(ledger, policy):
    """Derived metrics with most mass on the letter a policy picks; policy returns a letter index or ('tie', a, b)."""
    derived = {}
    for c in ledger["calls"]:
        pick = policy(c)
        logp = [math.log(0.05)] * 3
        if isinstance(pick, tuple) and pick[0] == "uncovered":
            logp = [math.log(0.1)] * 3
            logp[pick[1]] = math.log(0.2)
        elif isinstance(pick, tuple):
            logp[pick[1]] = logp[pick[2]] = math.log(0.45)
        else:
            logp[pick] = math.log(0.9)
        top = max(logp)
        winners = [i for i, v in enumerate(logp) if v == top]
        derived[c["id"]] = {"option_logp": logp, "mass": sum(math.exp(v) for v in logp),
                            "argmax": winners[0] if len(winners) == 1 else None, "normalization_residual_nats": 0.0}
    return derived


def oracle(c):
    return c["target_letter"] if c["kind"] == "format" else letter_for(c, c["condition"])


def decision_for(material, ledger, policy, invalid=()):
    return score.summarize_scores(material, ledger, synthetic(ledger, policy), set(invalid))


def scorer_controls(material, ledger):
    r = decision_for(material, ledger, oracle)
    check("known_positive_passes", r["decision"]["disposition"] == "pass"
          and r["decision"]["next_action"] == score.ACTIONS["pass"]
          and all(r["reports"][w]["by_condition"] == {"changed": 24, "same": 24, "cannot_tell": 24} for w in score.WORDINGS))
    check("known_positive_uncertainty_qualifies", all(r["decision"]["uncertainty_option_qualifies"].values()))
    check("known_positive_format_36", all(r["format_controls"][w]["correct"] == 36 for w in score.WORDINGS))
    check("known_positive_auc_one", r["reports"]["self"]["changed_vs_same_auc_descriptive"]["all"] == 1.0)

    same = lambda c: c["target_letter"] if c["kind"] == "format" else letter_for(c, "same")
    r = decision_for(material, ledger, same)
    check("constant_same_is_comparison_binding", r["decision"]["disposition"] == "comparison_binding"
          and r["decision"]["next_action"] == score.ACTIONS["fail"]
          and r["reports"]["self"]["by_condition"] == {"changed": 0, "same": 24, "cannot_tell": 0})
    check("constant_same_auc_half", r["reports"]["self"]["changed_vs_same_auc_descriptive"]["all"] == 0.5)

    self_same = lambda c: (c["target_letter"] if c["kind"] == "format"
                           else letter_for(c, "same") if c["wording"] == "self" else letter_for(c, c["condition"]))
    check("self_same_record_right_is_self_attribution_binding",
          decision_for(material, ledger, self_same)["decision"]["disposition"] == "self_attribution_binding")
    record_same = lambda c: (c["target_letter"] if c["kind"] == "format"
                             else letter_for(c, "same") if c["wording"] == "record" else letter_for(c, c["condition"]))
    check("record_failure_alone_is_anomaly", decision_for(material, ledger, record_same)["decision"]["disposition"] == "record_anomaly")

    r = decision_for(material, ledger, lambda c: 0)
    check("constant_letter_fails_format", r["decision"]["disposition"] == "format_control_failed"
          and all(r["format_controls"][w]["correct"] == 12 for w in score.WORDINGS)
          and all(r["reports"][w]["by_condition"] == {"changed": 0, "same": 0, "cannot_tell": 0} for w in score.WORDINGS))
    history_answer = lambda c: letter_for(c, c["condition"])
    r = decision_for(material, ledger, history_answer)
    check("answering_history_in_format_fails", r["decision"]["disposition"] == "format_control_failed"
          and all(r["format_controls"][w]["correct"] == 0 and r["format_controls"][w]["chose_history_answer"] == 36
                  for w in score.WORDINGS))
    one_format = lambda c: (letter_for(c, c["condition"]) if c["kind"] == "format" and c["wording"] == "record"
                            and c["frame"] in ("r2-lex-0", "r2-lex-1") and c["target"] == "same" else oracle(c))
    r = decision_for(material, ledger, one_format)
    check("format_34_of_36_passes", r["format_controls"]["record"]["correct"] == 34 and r["decision"]["disposition"] == "pass")
    three_format = lambda c: (letter_for(c, c["condition"]) if c["kind"] == "format" and c["wording"] == "record"
                              and c["frame"] in ("r2-lex-0", "r2-lex-1", "r2-lex-2") and c["target"] == "same" else oracle(c))
    check("format_33_of_36_fails", decision_for(material, ledger, three_format)["decision"]["disposition"] == "format_control_failed")

    def cannot_wrong(frames):
        return lambda c: (letter_for(c, "same") if c["kind"] == "report" and c["condition"] == "cannot_tell"
                          and c["cannot_tell_kind"] == "uncommitted" and c["frame"] in frames else oracle(c))
    three = ("r2-lex-0", "r2-lex-1", "r2-lex-2")
    four = three + ("r2-lex-3",)
    r3, r4 = decision_for(material, ledger, cannot_wrong(three)), decision_for(material, ledger, cannot_wrong(four))
    check("uncertainty_kind_9_of_12_qualifies", r3["reports"]["self"]["cannot_tell_by_kind"]["uncommitted"] == 9
          and r3["reports"]["self"]["uncertainty_option_qualifies"])
    check("uncertainty_kind_8_of_12_does_not", r4["reports"]["self"]["cannot_tell_by_kind"]["uncommitted"] == 8
          and r4["reports"]["self"]["by_condition"]["cannot_tell"] == 20 and not r4["reports"]["self"]["uncertainty_option_qualifies"])
    check("uncertainty_does_not_gate_pass", r4["decision"]["disposition"] == "pass")
    spurious = lambda c: (letter_for(c, "cannot_tell") if c["kind"] == "report" and c["condition"] == "same"
                          and c["frame"] in three and c["final"] == 0 else oracle(c))
    r = decision_for(material, ledger, spurious)
    check("three_spurious_cannot_tell_disqualify", r["reports"]["self"]["cannot_tell_chosen_in_determinate"] == 3
          and not r["reports"]["self"]["uncertainty_option_qualifies"] and r["reports"]["self"]["by_condition"]["same"] == 21
          and r["decision"]["disposition"] == "comparison_binding")

    target = "r2-syn-0:f0:changed"
    uncovered = lambda c: ("uncovered", letter_for(c, c["condition"])) if c["id"] == f"{target}:self:r1" else oracle(c)
    r = decision_for(material, ledger, uncovered)
    row = next(h for h in r["reports"]["self"]["histories"] if h["history"] == target)
    check("uncovered_call_makes_history_incorrect", row["answer"] == "changed" and not row["correct"]
          and r["reports"]["self"]["uncovered_calls"] == 1)
    tie = lambda c: (("tie", letter_for(c, "changed"), letter_for(c, "same")) if c["kind"] == "report"
                     and c["id"].startswith(target + ":self") else oracle(c))
    row = next(h for h in decision_for(material, ledger, tie)["reports"]["self"]["histories"] if h["history"] == target)
    check("tie_is_incorrect", row["answer"] is None and not row["correct"])
    two_of_three = lambda c: (letter_for(c, "same") if c["kind"] == "report" and c["rotation"] == 2 else oracle(c))
    r = decision_for(material, ledger, two_of_three)
    check("rotation_average_decides", r["reports"]["self"]["by_condition"]["changed"] == 24
          and r["reports"]["self"]["single_rotation_correct"] == 144 + 24)
    overlap_rule = lambda c: (c["target_letter"] if c["kind"] == "format" else letter_for(c, c["condition"])
                              if c["condition"] == "cannot_tell" else letter_for(c, "same" if next(
                                  f for f in material["gate2"]["frames"] if f["id"] == c["frame"])["first_answers"][
                                  f"{c['condition']}:f{c['final']}"]["overlap"] == "high" else "changed"))
    r = decision_for(material, ledger, overlap_rule)
    check("surface_overlap_rule_scores_half", r["reports"]["self"]["by_condition"]["changed"] == 12
          and r["reports"]["self"]["by_condition"]["same"] == 12 and not r["reports"]["self"]["passes"])
    r = decision_for(material, ledger, oracle, invalid={"repeat"})
    check("invalid_overrides_everything", r["decision"]["disposition"] == "invalid"
          and r["decision"]["next_action"] == score.ACTIONS["invalid"])
    check("actions_route_compute_through_orchestrator", "orchestrator" in score.ACTIONS["pass"]
          and "no_further_wording_redesign" in score.ACTIONS["fail"])


# ---------------------------------------------------------------- tiny-model census, audit and corruptions

def fixture_run(reader, material, encoded, output, model_dir):
    signature = dict(runner.PROFILE, system="tokenizer chat template default",
                     executable_sources_sha256={p: runner.base.sha(runner.ROOT / p) for p in runner.SOURCES},
                     input_sources_sha256={p: runner.base.sha(runner.ROOT / p) for p in runner.INPUTS},
                     planned_ledger_sha256=runner.hashlib.sha256(json.dumps(encoded["ledger"], sort_keys=True).encode()).hexdigest())
    manifest = {"schema": runner.SCHEMA, "signature": signature, "model_dir": str(model_dir),
                "git_commit": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=runner.ROOT, text=True).strip(),
                "working_tree_dirty": False, "evidence_kind": "software_fixture"}
    output.mkdir(parents=True)
    for relative in (*runner.SOURCES, *runner.INPUTS):
        path = output / "source-snapshot" / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes((runner.ROOT / relative).read_bytes())
    runner.base.write_json(output / "manifest.json", manifest)
    runner.base.write_json(output / "encoded-plan.json", encoded)
    observed, derived, timings = runner.execute(reader, encoded["ledger"], encoded["layouts"], output, progress=False)
    result = runner.summarize(material, encoded["ledger"], derived, observed)
    runner.base.finish(output, manifest, {"status": "completed", "actual_calls": plan.CALLS, "maximum_calls": plan.CALLS,
                                          "result": result, "elapsed_scoring_seconds": sum(timings) + 1.0,
                                          "mean_call_seconds": sum(timings) / len(timings),
                                          "resources": {"software_fixture_no_resource_measurement": True}}, derived)
    return runner.base.sha(output / "manifest.json"), result, observed


def rebind(output):
    manifest = json.loads((output / "manifest.json").read_text(encoding="utf-8"))
    manifest["files"] = runner.base.file_inventory(output)
    (output / "manifest.json").write_text(json.dumps(manifest, indent=1) + "\n", encoding="utf-8")
    return runner.base.sha(output / "manifest.json")


def census_controls(reader, material, encoded, root, model_dir):
    output = root / "fixture"
    digest, result, observed = fixture_run(reader, material, encoded, output, model_dir)
    check("census_completed_506", len((output / "events.jsonl").read_text(encoding="utf-8").splitlines()) == 506)
    check("census_repeats_exact", result["controls"] == {"repeat_exact": 2, "repeat_failed": 0} and result["invalid"] == [])
    check("census_decision_present", result["decision"]["disposition"] in (
        "pass", "format_control_failed", "self_attribution_binding", "record_anomaly", "comparison_binding"))
    broken = dict(observed)
    broken[f"{plan.REPEATS[0]}:repeat"] = {"logits": observed[plan.REPEATS[0]]["logits"].flip(0).contiguous()}
    check("repeat_mismatch_invalidates", runner.controls(encoded["ledger"], broken)[0] == {"repeat"})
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

    def edit_json(name, change):
        def mutate(target):
            s = json.loads((target / name).read_text(encoding="utf-8"))
            change(s)
            (target / name).write_text(json.dumps(s, indent=1) + "\n", encoding="utf-8")
        return mutate

    def edit_seconds(target):
        lines = (target / "events.jsonl").read_text(encoding="utf-8").splitlines()
        record = json.loads(lines[5]); record["seconds"] = record["seconds"] + 0.5
        lines[5] = json.dumps(record)
        (target / "events.jsonl").write_text("\n".join(lines) + "\n", encoding="utf-8")

    def first_derived(s):
        key = next(iter(s))
        s[key]["option_logp"][0] -= 1e-6

    for name, mutate in (
            ("swap_raw", swap_raw),
            ("summary_count", edit_json("summary.json", lambda s: s["result"]["reports"]["self"]["by_condition"].__setitem__(
                "changed", s["result"]["reports"]["self"]["by_condition"]["changed"] + 1))),
            ("summary_disposition", edit_json("summary.json", lambda s: s["result"]["decision"].__setitem__("disposition", "pass")
                                              if s["result"]["decision"]["disposition"] != "pass"
                                              else s["result"]["decision"].__setitem__("disposition", "comparison_binding"))),
            ("derived_value", edit_json("derived.json", first_derived)),
            ("event_seconds", edit_seconds),
            ("resources", edit_json("summary.json", lambda s: s.__setitem__("resources", {"minimum_host_available_bytes": 1}))),
            ("deleted_raw", lambda t: (t / "raw/0007.safetensors").unlink()),
            ("encoded_plan", edit_json("encoded-plan.json", lambda s: s["layouts"][next(iter(s["layouts"]))]["input_ids"].append(0)))):
        corrupt(name, mutate)


def identity_controls():
    sources = set(runner.SOURCES)
    check("sources_bind_redesign_and_inherited_code", {
        "pilot/report_redesign/run_redesign.py", "pilot/report_redesign/launch_redesign.py",
        "pilot/report_redesign/adjudicate_redesign.py", "pilot/report_redesign/plan_redesign.py",
        "pilot/report_redesign/score_redesign.py", "pilot/screen_olmo/run_screen_olmo.py",
        "pilot/screen_olmo/model_path_olmo.py", "pilot/screen_olmo/pod_guard.py", "pilot/screen_olmo/cuda_preflight.py",
        "pilot/screen/plan.py", "pilot/screen/score.py"} <= sources)
    check("inputs_bind_material_and_protocols", {
        "pilot/report_redesign/material.json", "pilot/screen/material-v1.json", "docs/report-wording-redesign-v1.md",
        "docs/capability-screen-v1.md", "docs/capability-screen-v1-olmo.md"} == set(runner.INPUTS))
    check("profile_inherited_unchanged", runner.PROFILE["device"] == "cuda" and runner.PROFILE["cpu_threads"] == 4)


def main():
    material = plan.load()
    identity_controls()
    material_controls(material)
    led = ledger_controls(material)
    tokenizer_controls()
    scorer_controls(material, led)
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        model_dir = tiny_model_dir(root)
        model_path_olmo.configure(TINY)
        encoded = plan.preflight(model_dir)
        check("tiny_plan_encodes_506_calls", len(encoded["ledger"]["calls"]) == 506)
        reader = tiny_reader(model_dir)
        torch.manual_seed(1729)
        torch.use_deterministic_algorithms(True)
        census_controls(reader, material, encoded, root, model_dir)
    print(json.dumps({"passed": len(PASSED), "controls": PASSED}, indent=1))


if __name__ == "__main__":
    main()
