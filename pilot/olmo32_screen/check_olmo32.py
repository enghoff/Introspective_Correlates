"""Software controls for the OLMo 3.1 32B screen (docs/olmo32-screen-v1.md). No language-model evidence.

- Checkpoint selection: unset, the profile is exactly the 7B's as frozen at the graded census's run commit; the 32B
  selection gives its own pinned files; any other value is refused.
- Launchers under each selection: output and preflight names, the child environment, and the 32B addendum gate.
- Tokenizer preflights of the three frozen censuses on the 32B's pinned tokenizer and template files.
- The 32B decision table on fixtures: every row, the order of rows, the secondary readout and the comparison.
Run: D:/ic-data/venv-olmo3/Scripts/python.exe -B pilot/olmo32_screen/check_olmo32.py
"""

import copy
import json
import os
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(HERE)]

import decide_olmo32 as d32  # noqa: E402

PY = sys.executable
TOKENIZER_32B = Path("D:/ic-data/olmo31-32b-instruct-tokenizer")
FROZEN_7B_COMMIT = "445c92afe9e927096745307a4dbf505278e5e104"
PASSED = []


def check(name, condition):
    if not condition:
        raise AssertionError(name)
    PASSED.append(name)


def probe(code, checkpoint=None):
    """Run code in a fresh interpreter with or without the selection variable; return (exit code, stdout)."""
    env = {k: v for k, v in os.environ.items() if k != "IC_OLMO_CHECKPOINT"}
    if checkpoint is not None:
        env["IC_OLMO_CHECKPOINT"] = checkpoint
    paths = [str(ROOT / p) for p in ("pilot/screen_olmo", "pilot/report_redesign", "pilot/graded_contrast",
                                     "pilot/screen", "pilot")]
    prelude = f"import sys, json; sys.path[:0] = {paths!r}\n"
    done = subprocess.run([PY, "-B", "-c", prelude + code], env=env, capture_output=True, text=True, cwd=ROOT)
    return done.returncode, done.stdout


def profile_controls():
    frozen = subprocess.check_output(["git", "show", f"{FROZEN_7B_COMMIT}:pilot/screen_olmo/olmo_profile.py"],
                                     cwd=ROOT, text=True)
    old = {}
    exec(compile(frozen, "frozen_olmo_profile", "exec"), old)
    code = ("import olmo_profile as p; print(json.dumps({'SPEC': p.SPEC, 'PROFILE': p.PROFILE, 'TAG': p.TAG, "
            "'ADDENDUM': p.ADDENDUM, 'SHARDS': p.SHARDS, 'WEIGHT_FILES': p.WEIGHT_FILES, 'DIMS': p.DIMS, "
            "'TOL': p.OFFPOD_FP64_TOLERANCE_NATS, 'CHECKPOINT': p.CHECKPOINT}))")
    rc, out = probe(code)
    now = json.loads(out)
    check("default_profile_is_the_frozen_7b", rc == 0 and now["SPEC"] == old["SPEC"] and now["PROFILE"] == old["PROFILE"]
          and now["SHARDS"] == list(old["SHARDS"]) and now["WEIGHT_FILES"] == list(old["WEIGHT_FILES"])
          and now["DIMS"] == old["DIMS"] and now["TOL"] == old["OFFPOD_FP64_TOLERANCE_NATS"]
          and now["TAG"] == "olmo7b" and now["ADDENDUM"] is None and now["CHECKPOINT"] == "olmo3-7b-instruct")
    rc, out = probe(code, "olmo3.1-32b-instruct")
    big = json.loads(out)
    check("selected_32b_profile", rc == 0 and big["SPEC"]["model"] == "allenai/Olmo-3.1-32B-Instruct"
          and big["SPEC"]["revision"] == "ac0587e4a7744a551c059d8cd17ba220bc940dae" and len(big["SHARDS"]) == 14
          and big["DIMS"] == {"hidden": 5120, "vocab": 100278, "layers": 64} and big["TAG"] == "olmo32b"
          and big["ADDENDUM"] == "docs/olmo32-screen-v1.md" and big["PROFILE"] == old["PROFILE"])
    check("32b_shares_the_7b_tokenizer_file", big["SPEC"]["files"]["tokenizer.json"] == old["SPEC"]["files"]["tokenizer.json"])
    check("32b_template_differs_and_is_pinned", big["SPEC"]["files"]["chat_template.jinja"]
          != old["SPEC"]["files"]["chat_template.jinja"])
    rc, _ = probe("import olmo_profile", "olmo-unknown")
    check("unknown_checkpoint_refused", rc != 0)
    local = {name: __import__("hashlib").sha256((TOKENIZER_32B / name).read_bytes()).hexdigest()
             for name in big["SPEC"]["files"] if not name.endswith(".safetensors")}
    check("local_32b_files_match_pins", all(local[n] == big["SPEC"]["files"][n] for n in local))


def launcher_controls():
    code = ("import launch_pod as a, launch_redesign as b, launch_graded as c; print(json.dumps({m.__name__: "
            "{'attempts': [x.as_posix() for x in m.ATTEMPTS], 'preflight': m.PREFLIGHT_NAME, 'env': m.CHILD_ENV, "
            "'addendum': m.ADDENDUM} for m in (a, b, c)}))")
    rc, out = probe(code)
    seven = json.loads(out)
    check("7b_launch_names_unchanged", rc == 0 and seven["launch_pod"]["attempts"] == [
        "/workspace/capability-screen-v1-olmo7b", "/workspace/capability-screen-v1-olmo7b-attempt2"]
        and seven["launch_pod"]["preflight"] == "olmo7b-cuda-preflight.json"
        and seven["launch_redesign"]["preflight"] == "olmo7b-redesign-cuda-preflight.json"
        and seven["launch_graded"]["attempts"][0] == "/workspace/graded-contrast-v1-olmo7b"
        and seven["launch_graded"]["preflight"] == "olmo7b-graded-cuda-preflight.json")
    check("7b_child_env_names_the_default", all(v["env"]["IC_OLMO_CHECKPOINT"] == "olmo3-7b-instruct"
                                                and v["addendum"] is None for v in seven.values()))
    rc, out = probe(code, "olmo3.1-32b-instruct")
    big = json.loads(out)
    check("32b_launch_names", rc == 0 and big["launch_pod"]["attempts"] == [
        "/workspace/capability-screen-v1-olmo32b", "/workspace/capability-screen-v1-olmo32b-attempt2"]
        and big["launch_redesign"]["attempts"][0] == "/workspace/report-redesign-v1-olmo32b"
        and big["launch_graded"]["attempts"][0] == "/workspace/graded-contrast-v1-olmo32b"
        and big["launch_pod"]["preflight"] == "olmo32b-cuda-preflight.json"
        and big["launch_redesign"]["preflight"] == "olmo32b-redesign-cuda-preflight.json"
        and big["launch_graded"]["preflight"] == "olmo32b-graded-cuda-preflight.json")
    check("32b_child_env_carries_the_selection", all(v["env"]["IC_OLMO_CHECKPOINT"] == "olmo3.1-32b-instruct"
                                                     for v in big.values()))
    frozen = "**Status: frozen before neural inference.**" in (ROOT / "docs/olmo32-screen-v1.md").read_text(encoding="utf-8")
    gate = ("import launch_graded as c\ntry:\n    c.require_frozen_clean(c.ROOT, c.ROOT / c.ADDENDUM)\n"
            "except SystemExit as e:\n    print('refused', e)\nelse:\n    print('allowed')")
    rc, out = probe(gate, "olmo3.1-32b-instruct")
    check("32b_launch_requires_the_frozen_addendum", rc == 0 and (out.startswith("refused") if not frozen
                                                                 else "not frozen" not in out))


def tokenizer_controls():
    code = (f"from pathlib import Path\nT = Path({str(TOKENIZER_32B)!r})\nimport plan, plan_redesign, plan_graded\n"
            "a, b, c = plan.preflight(T), plan_redesign.preflight(T), plan_graded.preflight(T)\n"
            "print(json.dumps({'v1': len(a['layouts']), 'redesign': len(b['layouts']), 'graded': len(c['layouts']), "
            "'max': max([*b['max_lengths'].values(), *c['max_lengths'].values()]), "
            "'tokens': [a['input_tokens'], b['input_tokens'], c['input_tokens']]}))")
    rc, out = probe(code, "olmo3.1-32b-instruct")
    r = json.loads(out)
    check("frozen_censuses_encode_on_32b_template", rc == 0 and r["v1"] == 1016 and r["redesign"] == 504
          and r["graded"] == 976 and r["max"] < 400)
    PASSED.append(f"(tokens v1/redesign/graded: {r['tokens']})")


def fixtures():
    load = lambda p: json.loads((ROOT / p).read_text(encoding="utf-8"))
    v1 = load("docs/results/capability-screen-v1-olmo7b/summary.json")
    rd = load("docs/results/report-redesign-v1-olmo7b/summary.json")
    gr = load("docs/results/graded-contrast-v1-olmo7b/summary.json")
    return v1, rd, gr


def set_graded(gr, disposition, reasons=()):
    g = copy.deepcopy(gr)
    g["result"]["decision"].update(disposition=disposition, reasons=list(reasons))
    return g


def decision_controls():
    v1, rd, gr = fixtures()
    r = d32.decide(v1, rd, gr)
    check("7b_records_map_to_graded_instrument_failed", r["disposition"] == "graded_instrument_failed"
          and r["reasons"] == ["format_control"] and r["secondary"]["categorical_report_qualifies"] is False
          and r["secondary_agrees_with_primary"] is True)
    r = d32.decide(v1, rd, set_graded(gr, "pass"))
    check("graded_pass_with_gate1_pass_is_pass", r["disposition"] == "pass" and r["next_action"] == d32.ACTIONS["pass"]
          and r["secondary_agrees_with_primary"] is False)
    for disp, mapped in d32.GRADED.items():
        r = d32.decide(v1, rd, set_graded(gr, disp, ["x"]))
        check(f"graded_{disp}_maps", r["disposition"] == mapped and r["next_action"].startswith("close_32b_screen"))
    for g1 in ("fail", "fail_format_limited"):
        v = copy.deepcopy(v1)
        v["result"]["decision"]["dispositions"]["gate1"] = g1
        r = d32.decide(v, rd, set_graded(gr, "pass"))
        check(f"gate1_{g1}_precedes_a_graded_pass", r["disposition"] == "answer_channel_failed"
              and r["reasons"] == [f"gate1_{g1}"])
    v = copy.deepcopy(v1)
    v["result"]["decision"]["computational_invalid_gates"] = ["gate2"]
    v["result"]["decision"]["dispositions"]["gate1"] = "fail"
    check("invalid_precedes_gate1", d32.decide(v, rd, gr)["disposition"] == "invalid")
    r2 = copy.deepcopy(rd)
    r2["result"]["decision"]["disposition"] = "invalid"
    r = d32.decide(v1, r2, set_graded(gr, "pass"))
    check("invalid_redesign_is_invalid_without_secondary", r["disposition"] == "invalid" and r["reasons"] == ["redesign"]
          and r["secondary"] is None)
    check("invalid_graded_is_invalid", d32.decide(v1, rd, set_graded(gr, "invalid"))["reasons"] == ["graded"])
    r = d32.decide(None, rd, gr)
    check("missing_census_is_incomplete_first", r["disposition"] == "incomplete" and r["reasons"] == ["v1"])
    try:
        d32.decide(v1, rd, set_graded(gr, "something_else"))
    except ValueError:
        PASSED.append("unexpected_graded_disposition_refused")
    else:
        raise AssertionError("unexpected_graded_disposition_refused")
    r3 = copy.deepcopy(rd)
    r3["result"]["reports"]["self"]["passes"] = True
    r3["result"]["decision"]["uncertainty_option_qualifies"]["self"] = True
    r = d32.decide(v1, r3, set_graded(gr, "pass"))
    check("secondary_pass_agrees_with_primary_pass", r["secondary"]["categorical_report_qualifies"] is True
          and r["secondary"]["uncertainty_option_qualifies"] is True and r["secondary_agrees_with_primary"] is True)
    r4 = copy.deepcopy(r3)
    r4["result"]["format_controls"]["self"]["passes"] = False
    check("secondary_needs_its_format_control", d32.secondary(r4)["categorical_report_qualifies"] is False
          and d32.secondary(r4)["uncertainty_option_qualifies"] is False)
    check("actions_never_authorise_a_successor", all("then_" in a or a.startswith("staged_") for a in d32.ACTIONS.values())
          and not any("larger" in a or "redesign" in a for a in d32.ACTIONS.values()))
    c = d32.compare(gr, gr)
    check("comparison_on_common_families", len(c["families"]) == 15 and all(
        abs(c[n]["mean_difference"]) < 1e-12 and c[n]["lower"] == 0.0 for n in ("primary", "decoy_interaction")))
    g2 = copy.deepcopy(gr)
    g2["result"]["usable_families"] = [f for f in g2["result"]["usable_families"] if f != "gc-00"]
    for name in ("primary", "low_overlap", "decoy_interaction", "conflict_interaction"):
        for f in g2["result"]["contrasts"][name]["per_family"]:
            g2["result"]["contrasts"][name]["per_family"][f] += 0.1
    c = d32.compare(g2, gr)
    check("comparison_pairs_by_family", len(c["families"]) == 14 and abs(c["primary"]["mean_difference"] - 0.1) < 1e-9)


def main():
    profile_controls()
    launcher_controls()
    tokenizer_controls()
    decision_controls()
    print(json.dumps({"passed": len([p for p in PASSED if not p.startswith("(")]), "controls": PASSED}, indent=1))


if __name__ == "__main__":
    main()
