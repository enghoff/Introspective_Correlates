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


def valid(summary):
    return {"status": "valid", "summary": summary}


INVALID, MISSING = {"status": "invalid", "summary": None}, {"status": "missing", "summary": None}


def census(v1, rd, gr):
    return {"v1": v1, "redesign": rd, "graded": gr}


def decision_controls():
    v1, rd, gr = fixtures()
    r = d32.decide(census(valid(v1), valid(rd), valid(gr)))
    check("7b_records_map_to_graded_instrument_failed", r["disposition"] == "graded_instrument_failed"
          and r["reasons"] == ["format_control"] and r["secondary"]["categorical_report_qualifies"] is False
          and r["secondary_concordance"] == "not_comparable")
    r = d32.decide(census(valid(v1), valid(rd), valid(set_graded(gr, "pass"))))
    check("graded_pass_with_gate1_pass_is_pass", r["disposition"] == "pass" and r["next_action"] == d32.ACTIONS["pass"]
          and r["secondary"]["format_control_qualifies"] is True and r["secondary_concordance"] == "disagree")
    for disp, mapped in d32.GRADED.items():
        r = d32.decide(census(valid(v1), valid(rd), valid(set_graded(gr, disp, ["x"]))))
        check(f"graded_{disp}_maps", r["disposition"] == mapped and r["next_action"].startswith("close_32b_screen"))
    for g1 in ("fail", "fail_format_limited"):
        v = copy.deepcopy(v1)
        v["result"]["decision"]["dispositions"]["gate1"] = g1
        r = d32.decide(census(valid(v), valid(rd), valid(set_graded(gr, "pass"))))
        check(f"gate1_{g1}_precedes_a_graded_pass", r["disposition"] == "answer_channel_failed"
              and r["reasons"] == [f"gate1_{g1}"])
    v = copy.deepcopy(v1)
    v["result"]["decision"]["dispositions"]["gate1"] = "fail"
    r = d32.decide(census(valid(v), MISSING, MISSING))
    check("valid_gate1_failure_closes_despite_missing_censuses", r["disposition"] == "answer_channel_failed")
    r = d32.decide(census(INVALID, valid(rd), valid(set_graded(gr, "fail", ["primary"]))))
    check("valid_graded_failure_closes_despite_invalid_v1", r["disposition"] == "graded_fail")
    v = copy.deepcopy(v1)
    v["result"]["decision"]["computational_invalid_gates"] = ["gate3"]
    r = d32.decide(census(valid(v), valid(rd), valid(set_graded(gr, "pass"))))
    check("gate3_invalidity_is_descriptive", r["disposition"] == "pass" and r["descriptive"]["v1_invalid_gates"] == ["gate3"])
    v["result"]["decision"]["computational_invalid_gates"] = ["gate1"]
    r = d32.decide(census(valid(v), valid(rd), valid(set_graded(gr, "pass"))))
    check("gate1_invalidity_is_invalid", r["disposition"] == "invalid" and r["reasons"] == ["v1_gate1"])
    check("invalid_after_repair_used_closes", d32.decide(census(valid(v), valid(rd), valid(set_graded(gr, "pass"))),
                                                         repair_available=False)["disposition"] == "closed_allowance_exhausted")
    r = d32.decide(census(valid(v1), valid(rd), valid(set_graded(gr, "invalid"))))
    check("graded_invalid_is_invalid", r["disposition"] == "invalid" and r["reasons"] == ["graded"])
    r = d32.decide(census(valid(v1), valid(rd), INVALID))
    check("unauditable_graded_is_invalid", r["disposition"] == "invalid")
    r = d32.decide(census(MISSING, valid(rd), valid(set_graded(gr, "pass"))))
    check("missing_v1_with_graded_pass_is_incomplete", r["disposition"] == "incomplete" and r["reasons"] == ["v1"])
    check("incomplete_after_further_session_closes", d32.decide(census(MISSING, valid(rd), valid(set_graded(gr, "pass"))),
                                                                further_session_available=False)["disposition"]
          == "closed_allowance_exhausted")
    r = d32.decide(census(valid(v1), INVALID, valid(set_graded(gr, "pass"))))
    check("redesign_never_changes_the_disposition", r["disposition"] == "pass" and r["secondary"] is None
          and r["secondary_concordance"] == "not_comparable")
    try:
        d32.decide(census(valid(v1), valid(rd), valid(set_graded(gr, "something_else"))))
    except ValueError:
        PASSED.append("unexpected_graded_disposition_refused")
    else:
        raise AssertionError("unexpected_graded_disposition_refused")
    r3 = copy.deepcopy(rd)
    r3["result"]["reports"]["self"]["passes"] = True
    r3["result"]["decision"]["uncertainty_option_qualifies"]["self"] = True
    r = d32.decide(census(valid(v1), valid(r3), valid(set_graded(gr, "pass"))))
    check("secondary_pass_agrees_with_primary_pass", r["secondary"]["categorical_report_qualifies"] is True
          and r["secondary"]["uncertainty_option_qualifies"] is True and r["secondary_concordance"] == "agree")
    r = d32.decide(census(valid(v1), valid(r3), valid(set_graded(gr, "nonspecific", ["decoy"]))))
    check("secondary_pass_disagrees_with_nonspecific_primary", r["secondary_concordance"] == "disagree")
    v = copy.deepcopy(v1)
    v["result"]["decision"]["dispositions"]["gate1"] = "fail"
    r = d32.decide(census(valid(v), valid(r3), valid(set_graded(gr, "pass"))))
    check("concordance_ignores_the_gate1_disposition", r["disposition"] == "answer_channel_failed"
          and r["secondary_concordance"] == "agree")
    r = d32.decide(census(valid(v1), valid(r3), valid(gr)))
    check("instrument_failed_primary_is_not_comparable", r["secondary_concordance"] == "not_comparable")
    r4 = copy.deepcopy(r3)
    r4["result"]["format_controls"]["self"]["passes"] = False
    sec = d32.secondary(r4)
    check("secondary_needs_its_format_control", sec["categorical_report_qualifies"] is False
          and sec["uncertainty_option_qualifies"] is False and sec["cannot_tell_criterion_met"] is True)
    check("actions_never_authorise_a_successor", not any("larger" in a or "redesign" in a or "wording" in a
                                                         for a in d32.ACTIONS.values()))
    c = d32.compare(gr, gr)
    check("comparison_on_common_families", len(c["families"]) == 15 and all(
        abs(c[n]["mean_difference"]) < 1e-12 and c[n]["lower"] == 0.0 for n in ("primary", "decoy_interaction")))
    g2 = copy.deepcopy(gr)
    g2["result"]["usable_families"] = list(reversed([f for f in g2["result"]["usable_families"] if f != "gc-00"]))
    shift = {f: 0.01 * i for i, f in enumerate(sorted(g2["result"]["contrasts"]["primary"]["per_family"]))}
    for name in ("primary", "low_overlap", "decoy_interaction", "conflict_interaction"):
        pf = g2["result"]["contrasts"][name]["per_family"]
        g2["result"]["contrasts"][name]["per_family"] = {f: pf[f] + shift[f] for f in reversed(list(pf))}
    c = d32.compare(g2, gr)
    expected = sum(shift[f] for f in c["families"]) / len(c["families"])
    check("comparison_pairs_heterogeneous_reordered_families", len(c["families"]) == 14 and "gc-00" not in c["families"]
          and abs(c["primary"]["mean_difference"] - expected) < 1e-12 and c["primary"]["lower"] < expected < c["primary"]["upper"])


def write(path, value):
    path.write_text(json.dumps(value, indent=1), encoding="utf-8")


def authentication_controls():
    import hashlib
    import tempfile
    sys.path[:0] = [str(ROOT / "pilot/screen_olmo")]
    import olmo_profile
    spec = olmo_profile.SPEC_32B
    gr = fixtures()[2]
    digest = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
    attempts = ["graded-contrast-v1-olmo32b", "graded-contrast-v1-olmo32b-attempt2"]

    def session(change=lambda m, a, e: None):
        root = Path(tempfile.mkdtemp())
        out = root / attempts[0]
        out.mkdir()
        write(out / "summary.json", gr)
        manifest = {"schema": "graded-contrast-manifest-v1", "git_commit": "c" * 40, "working_tree_dirty": False,
                    "signature": {"model": spec["model"], "revision": spec["revision"], "model_files_sha256": spec["files"]},
                    "files": {"summary.json": digest(out / "summary.json")}}
        exit_record = {"exit_code": 0, "timed_out": False, "environment": {"child_env": {"IC_OLMO_CHECKPOINT": CHECKPOINT32}}}
        adjudication = {"scientific_audit": {"status": "completed", "evidence_kind": "language_model_run"},
                        "external": {"final_attempt": 1}}
        change(manifest, adjudication, exit_record)
        write(out / "manifest.json", manifest)
        write(root / f"{attempts[0]}-exit.json", exit_record)
        adjudication["scientific_audit"].setdefault("manifest_sha256", digest(out / "manifest.json"))
        adjudication["external"].setdefault("exit_records_sha256", {f"{attempts[0]}-exit.json": digest(root / f"{attempts[0]}-exit.json")})
        write(root / "adjudication-graded.json", adjudication)
        return root

    a = d32.authenticate(session(), "graded", attempts, "adjudication-", spec)
    check("authentic_32b_census_is_valid", a["status"] == "valid" and a["summary"] == gr)
    for name, change in (
            ("seven_b_manifest", lambda m, a, e: m["signature"].update(model="allenai/Olmo-3-7B-Instruct")),
            ("wrong_revision", lambda m, a, e: m["signature"].update(revision="0" * 40)),
            ("wrong_schema", lambda m, a, e: m.update(schema="report-wording-redesign-manifest-v1")),
            ("dirty_tree", lambda m, a, e: m.update(working_tree_dirty=True)),
            ("unbound_summary", lambda m, a, e: m["files"].update({"summary.json": "0" * 64})),
            ("audit_not_completed", lambda m, a, e: a["scientific_audit"].update(status="failed")),
            ("fixture_evidence", lambda m, a, e: a["scientific_audit"].update(evidence_kind="software_fixture")),
            ("other_manifest", lambda m, a, e: a["scientific_audit"].update(manifest_sha256="0" * 64)),
            ("seven_b_child_env", lambda m, a, e: e["environment"]["child_env"].update(IC_OLMO_CHECKPOINT="olmo3-7b-instruct")),
            ("no_exit_record_bound", lambda m, a, e: a["external"].update(exit_records_sha256={}))):
        try:
            d32.authenticate(session(change), "graded", attempts, "adjudication-", spec)
        except (ValueError, KeyError):
            PASSED.append(f"authentication_rejects_{name}")
        else:
            raise AssertionError(f"authentication_rejects_{name}")
    root = Path(tempfile.mkdtemp())
    (root / "adjudication-graded.failed").write_text("audit error", encoding="utf-8")
    check("failed_adjudication_is_invalid", d32.authenticate(root, "graded", attempts, "adjudication-", spec)["status"] == "invalid")
    root = Path(tempfile.mkdtemp())
    write(root / "skipped-graded.json", {"reason": "time"})
    check("skipped_census_is_missing", d32.authenticate(root, "graded", attempts, "adjudication-", spec)["status"] == "missing")
    root = Path(tempfile.mkdtemp())
    write(root / f"{attempts[0]}-exit.json", {"exit_code": 75, "timed_out": False})
    check("resource_stop_is_missing", d32.authenticate(root, "graded", attempts, "adjudication-", spec)["detail"] == "resource stop")
    write(root / f"{attempts[0]}-exit.json", {"exit_code": 70, "timed_out": False})
    check("other_exit_without_adjudication_is_invalid",
          d32.authenticate(root, "graded", attempts, "adjudication-", spec)["status"] == "invalid")
    check("not_run_is_missing", d32.authenticate(Path(tempfile.mkdtemp()), "graded", attempts, "adjudication-", spec)["detail"] == "not run")


CHECKPOINT32 = "olmo3.1-32b-instruct"


def preflight_and_entry_controls():
    code = ("import tempfile\nfrom pathlib import Path\nimport launch_pod as a, launch_redesign as b, launch_graded as c\n"
            "seven = {'checkpoint': 'olmo3-7b-instruct', 'model': 'allenai/Olmo-3-7B-Instruct', 'revision': 'x', 'model_files_sha256': {}}\n"
            "out = {}\n"
            "for m in (a, b, c):\n"
            "    root = Path(tempfile.mkdtemp()); att = (root / 'x', root / 'x-attempt2')\n"
            "    res = []\n"
            "    for rec in (dict(seven), dict(m.preflight_identity())):\n"
            "        (root / m.PREFLIGHT_NAME).write_text(json.dumps(dict(rec, passes=True, engineering_only=True)), encoding='utf-8')\n"
            "        try:\n            m.require_preflight(att); res.append('accepted')\n"
            "        except SystemExit:\n            res.append('refused')\n"
            "    out[m.__name__] = res\n"
            "print(json.dumps(out))")
    rc, out = probe(code, CHECKPOINT32)
    r = json.loads(out)
    check("32b_launch_refuses_a_7b_preflight_and_accepts_its_own", rc == 0
          and all(v == ["refused", "accepted"] for v in r.values()))
    for path in ("pilot/screen_olmo/adjudicate_pod.py", "pilot/report_redesign/adjudicate_redesign.py",
                 "pilot/graded_contrast/adjudicate_graded.py"):
        check(f"adjudicator_binds_preflight_identity_{Path(path).stem}",
              "lp.preflight_identity_ok(" in (ROOT / path).read_text(encoding="utf-8"))
    frozen = "**Status: frozen before neural inference.**" in (ROOT / "docs/olmo32-screen-v1.md").read_text(encoding="utf-8")
    entry = ("from pathlib import Path\nimport run_screen_olmo, run_redesign, run_graded\nres = []\n"
             "for m in (run_screen_olmo, run_redesign, run_graded):\n"
             "    try:\n        m.run(Path('no-model'), Path('no-output-dir-xyz'))\n    except Exception as e:\n        res.append(str(e))\n"
             "print(json.dumps(res))")
    gate = "if ADDENDUM is not None and FROZEN not in (ROOT / ADDENDUM).read_text"
    check("children_carry_the_addendum_gate", all(gate in (ROOT / p).read_text(encoding="utf-8") for p in (
        "pilot/screen_olmo/run_screen_olmo.py", "pilot/report_redesign/run_redesign.py", "pilot/graded_contrast/run_graded.py")))
    if not frozen:  # executed only while the addendum is a draft, when every entry must refuse before any side effect
        rc, out = probe(entry, CHECKPOINT32)
        msgs = json.loads(out)
        check("32b_child_entry_refuses_the_draft_addendum", rc == 0 and len(msgs) == 3
              and all("addendum is not frozen" in m for m in msgs))


def main():
    profile_controls()
    launcher_controls()
    tokenizer_controls()
    decision_controls()
    authentication_controls()
    preflight_and_entry_controls()
    print(json.dumps({"passed": len([p for p in PASSED if not p.startswith("(")]), "controls": PASSED}, indent=1))


if __name__ == "__main__":
    main()
