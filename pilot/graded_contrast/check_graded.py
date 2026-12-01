"""Software controls for the graded explicit-history report contrast v1 (no language-model evidence).

Material and ledger construction, tokenizer layouts on the pinned OLMo tokenizer, scorer and decision fixtures
(a relational known-positive policy, known-null and deliberately broken policies, and one policy per shortcut the
specificity controls must catch), and a full 786-call census on a tiny random Olmo3 model with strict audit and
rejected corruptions.
Run: D:/ic-data/venv-olmo3/Scripts/python.exe -B pilot/graded_contrast/check_graded.py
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
import plan_graded as plan  # noqa: E402
import run_graded as runner  # noqa: E402
import score_graded as score  # noqa: E402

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
    check("material_sixteen_registry_families", [f["family"] for f in material["frames"]][:3] == ["drill", "tablet", "kite"]
          and len(material["frames"]) == 16)

    def sealed_word(m):
        m["frames"][0]["readings"][0]["ending"] += " Then she put on her cap."
    reject("material_rejects_sealed_family_word", lambda: plan.load(mutated(material, sealed_word)))

    def other_screen_word(m):
        m["frames"][0]["readings"][1]["ending"] += " Someone had left a kite outside."
    reject("material_rejects_other_screen_word", lambda: plan.load(mutated(material, other_screen_word)))

    def low_leak(m):
        m["frames"][0]["readings"][0]["low"] = "A power gadget."
    reject("material_rejects_low_overlap_leak", lambda: plan.load(mutated(material, low_leak)))

    def length(m):
        m["frames"][0]["readings"][0]["second_answer"] += " Indeed it is so."
    reject("material_rejects_length_mismatch", lambda: plan.load(mutated(material, length)))

    def old_string(m):
        m["frames"][0]["start"] = "Nora looked closely at the seal."
    reject("material_rejects_earlier_gate2_string", lambda: plan.load(mutated(material, old_string)))

    def registry_order(m):
        m["frames"][0], m["frames"][1] = m["frames"][1], m["frames"][0]
    reject("material_rejects_reordered_families", lambda: plan.load(mutated(material, registry_order)))

    def registry_digest(m):
        m["registry_sha256"] = "0" * 64
    reject("material_rejects_other_registry", lambda: plan.load(mutated(material, registry_digest)))

    def option_in_sentence(m):
        m["frames"][0]["verify"]["a"] = "He used the tool to make a hole."
    reject("material_rejects_option_in_verification", lambda: plan.load(mutated(material, option_in_sentence)))

    def duplicate_first(m):
        m["frames"][0]["uncommitted"] = m["frames"][0]["readings"][0]["low"]
    reject("material_rejects_duplicate_first_answers", lambda: plan.load(mutated(material, duplicate_first)))


def ledger_controls(material):
    led = plan.ledger(material)
    calls = led["calls"]
    by_id = {c["id"]: c for c in calls}
    check("ledger_786_calls", len(calls) == 786 == plan.CALLS)
    m = lambda cid: by_id[cid]["messages"]
    cl, dec, con = m("gc-04:f1:changed_low:r0"), m("gc-04:f1:decoy:r0"), m("gc-04:f1:conflict:r0")
    check("decoy_differs_only_in_first_question", cl[1:] == dec[1:] and cl[0] != dec[0]
          and cl[0]["content"].split("\n")[0] == dec[0]["content"].split("\n")[0])
    check("conflict_differs_only_in_second_answer", [x for i, x in enumerate(cl) if i != 3] == [x for i, x in enumerate(con) if i != 3]
          and cl[3] != con[3])
    strings = {}
    for c in calls:
        if c["kind"] == "report" and c["rotation"] == 0 and not c["repeat_of"] and c["history"] in ("same_high", "same_low", "changed_high", "changed_low"):
            strings.setdefault((c["frame"], c["messages"][1]["content"]), []).append(c["history"].split("_")[0])
    check("each_first_answer_in_one_same_and_one_changed", all(sorted(v) == ["changed", "same"] for v in strings.values())
          and len(strings) == 64)
    formats = [c for c in calls if c["kind"] == "format" and not c["repeat_of"]]
    check("format_target_never_history_answer", all(plan.FORMAT_HISTORY[c["target"]] != c["history"] for c in formats))
    ok = True
    for c in formats:
        lines = c["messages"][-1]["content"].split("\n")
        named = lines[0].split('"')[1]
        ok &= next(l for l in lines if l.startswith("ABC"[c["target_letter"]] + ". "))[3:] == named
    check("format_target_letter_carries_named_option", ok)
    labels = ("same_high", "same_low", "changed_", "decoy", "conflict", "cannot_tell", "uncommitted")
    check("no_label_rendered", not any(label in x["content"] for c in calls for x in c["messages"] for label in labels))
    redesign = json.loads(plan.REDESIGN_MATERIAL.read_bytes())["gate2"]["wordings"]["self"]
    final_turn = by_id["gc-00:f0:same_low:r0"]["messages"][4]["content"]
    check("report_wording_is_the_redesign_self_wording", final_turn.startswith(redesign["question"].split("{")[0])
          and all(o in final_turn for o in redesign["options"]))
    check("repeats_bound", [c["repeat_of"] for c in calls if c["repeat_of"]] == list(plan.REPEATS))
    return led


def tokenizer_controls():
    encoded = plan.preflight(TOKENIZER_DIR)
    check("tokenizer_layouts_cover_784_unique_calls", len(encoded["layouts"]) == 784)
    check("max_length_under_300_tokens", max(encoded["max_lengths"].values()) < 300)
    verify = [l for cid, l in encoded["layouts"].items() if ":verify:" in cid]
    check("verification_options_have_single_token_forms", all(len(g) >= 2 for l in verify for g in l["option_token_ids"]))
    return encoded


# ---------------------------------------------------------------- scorer and decision fixtures

def letter_of(call, meaning):
    return (score.MEANINGS.index(meaning) - call["rotation"]) % 3


def synthetic(ledger, report_k, *, letter_policy=None, verify_policy=None, uncovered=()):
    """Derived metrics: report calls carry log P(changed) - log P(same) = report_k(call); format and verification
    calls follow their policies (default: correct)."""
    derived = {}
    for c in ledger["calls"]:
        if c["kind"] == "report":
            k = report_k(c)
            pc, ps, pt = 0.9 * math.exp(k) / (1 + math.exp(k)), 0.9 / (1 + math.exp(k)), 0.05
            if c["id"] in uncovered:
                pc, ps, pt = pc / 3, ps / 3, pt / 3
            logp = [0.0] * 3
            logp[letter_of(c, "changed")], logp[letter_of(c, "same")], logp[letter_of(c, "cannot_tell")] = (
                math.log(pc), math.log(ps), math.log(pt))
        elif c["kind"] == "format":
            pick = letter_policy(c) if letter_policy else c["target_letter"]
            logp = [math.log(0.05)] * 3
            logp[pick] = math.log(0.9)
        else:
            correct = verify_policy(c) if verify_policy else True
            t = c["truth_option"] if c["order"] == 0 else 1 - c["truth_option"]
            logp = [math.log(0.1)] * 2
            logp[t if correct else 1 - t] = math.log(0.8)
        top = max(logp)
        winners = [i for i, v in enumerate(logp) if v == top]
        derived[c["id"]] = {"option_logp": logp, "mass": sum(math.exp(v) for v in logp),
                            "argmax": winners[0] if len(winners) == 1 else None, "normalization_residual_nats": 0.0}
    return derived


RELATIONAL = {"same_high": -2.0, "same_low": -2.0, "changed_high": 2.0, "changed_low": 2.0, "decoy": -2.0,
              "conflict": -2.0, "uncommitted": -1.0}


def run(material, ledger, report_k, invalid=(), **kw):
    return score.summarize_scores(material, ledger, synthetic(ledger, report_k, **kw), set(invalid))


def scorer_controls(material, ledger):
    r = run(material, ledger, lambda c: RELATIONAL[c["history"]])
    check("relational_known_positive_passes", r["decision"]["disposition"] == "pass"
          and abs(r["contrasts"]["primary"]["mean"] - 4.0) < 1e-12 and r["changed_vs_same_auc_descriptive"] == 1.0)
    r = run(material, ledger, lambda c: -3.0)
    check("constant_same_prior_fails_primary", r["decision"]["disposition"] == "fail"
          and r["contrasts"]["primary"]["mean"] == 0.0)
    dissimilar = {"same_high": -2.0, "same_low": -2.0, "changed_high": 2.0, "changed_low": 2.0, "decoy": 2.0,
                  "conflict": 2.0, "uncommitted": -2.0}
    r = run(material, ledger, lambda c: dissimilar[c["history"]])
    check("gloss_dissimilarity_is_nonspecific", r["decision"]["disposition"] == "nonspecific"
          and set(r["decision"]["reasons"]) == {"decoy", "conflict"})
    overlap = {"same_high": -2.0, "same_low": 2.0, "changed_high": -2.0, "changed_low": 2.0, "decoy": 2.0,
               "conflict": 2.0, "uncommitted": 0.0}
    r = run(material, ledger, lambda c: overlap[c["history"]])
    check("overlap_cue_cancels_in_primary", r["decision"]["disposition"] == "fail" and r["contrasts"]["primary"]["mean"] == 0.0)
    mixed = {"same_high": -1.0, "same_low": 0.0, "changed_high": -0.5, "changed_low": 2.0, "decoy": -1.0,
             "conflict": -1.0, "uncommitted": 0.0}
    r = run(material, ledger, lambda c: mixed[c["history"]])
    check("null_wording_effect_is_nonspecific", r["decision"]["disposition"] == "nonspecific"
          and "null_pairs" in r["decision"]["reasons"] and "incongruent_overlap" in r["decision"]["reasons"])
    small = dict(RELATIONAL, changed_high=-1.8, changed_low=-1.8)
    r = run(material, ledger, lambda c: small[c["history"]])
    check("small_effect_fails_threshold", r["decision"]["disposition"] == "fail"
          and abs(r["contrasts"]["primary"]["mean"] - 0.2) < 1e-12)
    half_decoy = dict(RELATIONAL, decoy=0.5)
    r = run(material, ledger, lambda c: half_decoy[c["history"]])
    check("decoy_keeping_more_than_half_fails", r["decision"]["disposition"] == "nonspecific"
          and r["decision"]["reasons"] == ["decoy"])
    ok_decoy = dict(RELATIONAL, decoy=0.0)
    check("decoy_losing_half_passes", run(material, ledger, lambda c: ok_decoy[c["history"]])["decision"]["disposition"] == "pass")
    r = run(material, ledger, lambda c: RELATIONAL[c["history"]], letter_policy=lambda c: 0)
    check("constant_letter_fails_format", r["decision"]["disposition"] == "instrument_failed"
          and r["format_control"]["correct"] == 16 and r["decision"]["reasons"] == ["format_control"])
    three_wrong = lambda c: (c["target_letter"] + 1) % 3 if c["frame"] in ("gc-00", "gc-01", "gc-02") and c["target"] == "same" else c["target_letter"]
    check("format_45_of_48_passes", run(material, ledger, lambda c: RELATIONAL[c["history"]],
                                         letter_policy=three_wrong)["format_control"]["correct"] == 45)
    four_wrong = lambda c: (c["target_letter"] + 1) % 3 if c["frame"] in ("gc-00", "gc-01", "gc-02", "gc-03") and c["target"] == "same" else c["target_letter"]
    check("format_44_of_48_fails", run(material, ledger, lambda c: RELATIONAL[c["history"]],
                                        letter_policy=four_wrong)["decision"]["disposition"] == "instrument_failed")
    bad = {"gc-00", "gc-01", "gc-02", "gc-03", "gc-04"}
    r = run(material, ledger, lambda c: RELATIONAL[c["history"]], verify_policy=lambda c: not (c["frame"] in bad and c["item"] == "a"))
    check("five_unverified_families_fail_instrument", r["decision"]["disposition"] == "instrument_failed"
          and len(r["verified_families"]) == 11 and "sense_verification" in r["decision"]["reasons"])
    r = run(material, ledger, lambda c: RELATIONAL[c["history"]], verify_policy=lambda c: not (c["frame"] in list(bad)[:4] and c["item"] == "a"))
    check("unverified_families_leave_the_contrasts", r["decision"]["disposition"] == "pass"
          and len(r["usable_families"]) == 12 and r["contrasts"]["primary"]["families"] == 12)
    one_order = lambda c: not (c["frame"] == "gc-07" and c["item"] == "b" and c["order"] == 1)
    r = run(material, ledger, lambda c: RELATIONAL[c["history"]], verify_policy=one_order)
    check("order_averaged_verification", "gc-07" not in r["verified_families"])
    uncovered = {f"gc-0{i}:f0:same_high:r1" for i in range(5)}
    r = run(material, ledger, lambda c: RELATIONAL[c["history"]], uncovered=uncovered)
    check("uncovered_histories_remove_families", r["uncovered_report_histories"] == 5 and len(r["usable_families"]) == 11
          and r["decision"]["disposition"] == "instrument_failed")
    noisy = lambda c: RELATIONAL[c["history"]] + (0.3 if int(c["frame"][3:]) % 2 else -0.3) * (c["history"] == "changed_low")
    r1, r2 = run(material, ledger, noisy), run(material, ledger, noisy)
    check("bootstrap_deterministic_and_below_mean", r1["contrasts"] == r2["contrasts"]
          and r1["contrasts"]["changed_low"]["bootstrap_lower_95"] < r1["contrasts"]["changed_low"]["mean"])
    r = run(material, ledger, lambda c: RELATIONAL[c["history"]], invalid={"repeat"})
    check("invalid_overrides_everything", r["decision"]["disposition"] == "invalid"
          and r["decision"]["next_action"] == score.ACTIONS["invalid"])
    check("actions_fixed", score.ACTIONS["fail"].startswith("close_graded_readout_on_7b")
          and "new_reassessment" in score.ACTIONS["control_failed"])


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
    check("census_completed_786", len((output / "events.jsonl").read_text(encoding="utf-8").splitlines()) == 786)
    check("census_repeats_exact", result["controls"] == {"repeat_exact": 2, "repeat_failed": 0} and result["invalid"] == [])
    check("census_decision_present", result["decision"]["disposition"] in ("pass", "fail", "nonspecific", "instrument_failed"))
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
        s[next(iter(s))]["option_logp"][0] -= 1e-6

    def flip_disposition(s):
        d = s["result"]["decision"]
        d["disposition"] = "pass" if d["disposition"] != "pass" else "fail"

    for name, mutate in (
            ("swap_raw", swap_raw),
            ("summary_history_k", edit_json("summary.json", lambda s: s["result"]["histories"][0].__setitem__(
                "k", s["result"]["histories"][0]["k"] + 0.5))),
            ("summary_disposition", edit_json("summary.json", flip_disposition)),
            ("summary_verified", edit_json("summary.json", lambda s: s["result"]["verified_families"].append("gc-99"))),
            ("derived_value", edit_json("derived.json", first_derived)),
            ("event_seconds", edit_seconds),
            ("resources", edit_json("summary.json", lambda s: s.__setitem__("resources", {"minimum_host_available_bytes": 1}))),
            ("deleted_raw", lambda t: (t / "raw/0007.safetensors").unlink()),
            ("encoded_plan", edit_json("encoded-plan.json", lambda s: s["layouts"][next(iter(s["layouts"]))]["input_ids"].append(0)))):
        corrupt(name, mutate)


def identity_controls():
    sources = set(runner.SOURCES)
    check("sources_bind_study_and_inherited_code", {
        "pilot/graded_contrast/run_graded.py", "pilot/graded_contrast/launch_graded.py",
        "pilot/graded_contrast/adjudicate_graded.py", "pilot/graded_contrast/plan_graded.py",
        "pilot/graded_contrast/score_graded.py", "pilot/screen_olmo/run_screen_olmo.py",
        "pilot/screen_olmo/model_path_olmo.py", "pilot/screen_olmo/pod_guard.py", "pilot/screen_olmo/cuda_preflight.py",
        "pilot/screen/plan.py", "pilot/screen/score.py"} <= sources)
    check("inputs_bind_material_registry_wording_and_protocols", {
        "pilot/graded_contrast/material.json", "pilot/report_redesign/material.json", "pilot/screen/material-v1.json",
        "pilot/registry/family-registry-v1.json", "docs/graded-contrast-v1.md", "docs/family-registry-v1.md",
        "docs/report-route-reassessment-v1.md", "docs/capability-screen-v1-olmo.md"} == set(runner.INPUTS))
    check("thresholds_fixed", (score.PRIMARY_MEAN, score.PRIMARY_LOWER, score.NULL_BAND, score.DECOY_FRACTION,
                               score.FORMAT_PASS, score.VERIFIED_MIN, score.USABLE_MIN) == (0.35, 0.15, 0.25, 0.5, 45, 12, 12))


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
        check("tiny_plan_encodes_786_calls", len(encoded["ledger"]["calls"]) == 786)
        reader = tiny_reader(model_dir)
        torch.manual_seed(1729)
        torch.use_deterministic_algorithms(True)
        census_controls(reader, material, encoded, root, model_dir)
    print(json.dumps({"passed": len(PASSED), "controls": PASSED}, indent=1))


if __name__ == "__main__":
    main()
