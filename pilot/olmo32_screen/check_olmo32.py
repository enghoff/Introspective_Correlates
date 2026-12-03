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
    def ended(records, failed=False):
        root = Path(tempfile.mkdtemp())
        for name, record in zip(attempts, records):
            write(root / f"{name}-exit.json", record)
        if failed:
            (root / "adjudication-graded.failed").write_text("final attempt did not complete", encoding="utf-8")
        return d32.authenticate(root, "graded", attempts, "adjudication-", spec)

    for name, records, failed, status in (
            ("resource_stop_is_missing", [RESOURCE], False, "missing"),
            ("resource_stop_with_failed_adjudication_is_missing", [RESOURCE], True, "missing"),
            ("backstop_is_missing", [BACKSTOP], False, "missing"),
            ("resource_then_backstop_on_attempt_2_is_missing", [RESOURCE, BACKSTOP], True, "missing"),
            ("exit_75_without_a_recorded_breach_is_invalid", [dict(RESOURCE, stop_records={})], False, "invalid"),
            ("guard_fault_is_invalid", [dict(RESOURCE, stop_records={"guard-fault.json": {}})], False, "invalid"),
            ("other_exit_without_adjudication_is_invalid", [FAILED], False, "invalid"),
            ("completed_run_with_failed_adjudication_is_invalid", [COMPLETED], True, "invalid"),
            ("completed_run_not_adjudicated_is_invalid", [COMPLETED], False, "invalid"),
            ("resource_then_failed_attempt_2_is_invalid", [RESOURCE, FAILED], False, "invalid")):
        check(name, ended(records, failed)["status"] == status)
    check("attempts_used_counted", ended([RESOURCE, BACKSTOP])["attempts_used"] == 2)
    check("not_run_is_missing", d32.authenticate(Path(tempfile.mkdtemp()), "graded", attempts, "adjudication-", spec)["detail"] == "not run")


COMPLETED = {"exit_code": 0, "timed_out": False, "stop_records": {}}
RESOURCE = {"exit_code": 75, "timed_out": False, "elapsed_seconds": 100.0, "timeout_seconds": 3660,
            "stop_records": {"resource-stop.json": {"reason": "host_memory_floor", "measurements": {"host_available": -1}}}}
BACKSTOP = {"exit_code": -9, "timed_out": True, "elapsed_seconds": 3660.2, "timeout_seconds": 3660, "stop_records": {}}
FAILED = {"exit_code": 1, "timed_out": False, "elapsed_seconds": 50.0, "timeout_seconds": 3660, "stop_records": {}}


CHECKPOINT32 = "olmo3.1-32b-instruct"
C, D = "c" * 40, "d" * 40
OFF = "offpod-adjudication-"
FAKE_ATTEMPTS = {n: [f"{n}-a1", f"{n}-a2"] for n in d32.CENSUSES}


def fake_names(census):
    return FAKE_ATTEMPTS[census], f"{census}-preflight.json"


def put_valid(root, census, summary, commit, retry=False, offpod=True):
    """Write an authentic-looking valid census into a session directory (attempt 2 used when retry is set), with its
    on-pod adjudication and, when offpod is set, the same record as its off-pod adjudication."""
    import hashlib
    sys.path[:0] = [str(ROOT / "pilot/screen_olmo")]
    import olmo_profile
    spec = olmo_profile.SPEC_32B
    digest = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
    names = FAKE_ATTEMPTS[census][:2 if retry else 1]
    out = root / names[-1]
    out.mkdir()
    write(out / "summary.json", summary)
    write(out / "manifest.json", {"schema": d32.SCHEMAS[census], "git_commit": commit, "working_tree_dirty": False,
                                  "signature": {"model": spec["model"], "revision": spec["revision"],
                                                "model_files_sha256": spec["files"]},
                                  "files": {"summary.json": digest(out / "summary.json")}})
    env = {"environment": {"child_env": {"IC_OLMO_CHECKPOINT": CHECKPOINT32}}, "commit": commit}
    records = ([dict(RESOURCE, **env)] if retry else []) + [dict(COMPLETED, **env)]
    for name, record in zip(names, records):
        write(root / f"{name}-exit.json", record)
    adjudication = {
        "scientific_audit": {"status": "completed", "evidence_kind": "language_model_run",
                             "manifest_sha256": digest(out / "manifest.json")},
        "external": {"final_attempt": len(names),
                     "exit_records_sha256": {f"{n}-exit.json": digest(root / f"{n}-exit.json") for n in names}}}
    for prefix in (d32.ONPOD_PREFIX, d32.OFFPOD_PREFIX) if offpod else (d32.ONPOD_PREFIX,):
        write(root / f"{prefix}{census}.json", adjudication)


def session_controls():
    import tempfile
    sys.path[:0] = [str(ROOT / "pilot/screen_olmo")]
    import olmo_profile
    spec = olmo_profile.SPEC_32B
    v1, rd, gr = fixtures()
    gpass = set_graded(gr, "pass")
    summaries = {"graded": gpass, "v1": v1, "redesign": rd}

    def session(number, valid_censuses, planned=d32.CENSUSES, commit=C, prior=None, retry=(), skipped=(), exits=None,
                record_commit=None, offpod=True, admit=True):
        root = Path(tempfile.mkdtemp())
        for name in valid_censuses:
            put_valid(root, name, summaries[name], commit, retry=name in retry, offpod=offpod)
        for name in skipped:
            write(root / f"skipped-{name}.json", {"reason": "scheduling"})
        for name, rec in (exits or {}).items():
            write(root / f"{name}-exit.json", dict({"commit": commit}, **rec))
        record = {"session": number, "commit": record_commit or commit, "censuses_planned": list(planned),
                  "prior_session_sha256": d32.sha(prior / "session.json") if prior else None}
        if prior is not None and admit:
            try:
                record["admission"] = d32.admission(prior, fake_names, spec)[1]
            except ValueError:
                record["admission"] = None
        write(root / "session.json", record)
        return root

    def refused(name, directories):
        try:
            d32.combine(directories, OFF, spec, names=fake_names)
        except ValueError:
            PASSED.append(name)
        else:
            raise AssertionError(name)

    s1 = session(1, d32.CENSUSES)
    merged, sessions = d32.combine([s1], OFF, spec, names=fake_names)
    check("one_complete_session_is_a_pass", d32.decide(merged)["disposition"] == "pass" and len(sessions) == 1)
    s1 = session(1, ["graded", "redesign"], skipped=["v1"])
    merged, _ = d32.combine([s1], OFF, spec, names=fake_names)
    r = d32.decide(merged)
    check("missing_v1_asks_for_the_further_session", r["disposition"] == "incomplete"
          and r["next_session"] == {"further": ["v1"], "repair_candidates": []})
    s2 = session(2, ["v1"], planned=["v1"], prior=s1)
    merged, sessions = d32.combine([s1, s2], OFF, spec, names=fake_names)
    check("further_session_completes_the_screen", d32.decide(merged, False, False)["disposition"] == "pass"
          and merged["graded"]["bound"] == sessions[0]["entries"]["graded"]["bound"])
    s2 = session(2, [], planned=["v1"], prior=s1, skipped=["v1"])
    merged, _ = d32.combine([s1, s2], OFF, spec, names=fake_names)
    check("still_missing_after_session_2_closes", d32.decide(merged, False, False)["disposition"] == "closed_allowance_exhausted")
    refused("session_2_must_bind_session_1", [s1, session(2, ["v1"], planned=["v1"])])
    refused("session_2_cannot_rerun_a_valid_census", [s1, session(2, ["graded", "v1"], planned=["graded", "v1"], prior=s1)])
    refused("further_session_keeps_session_1s_commit", [s1, session(2, ["v1"], planned=["v1"], prior=s1, commit=D)])
    refused("session_2_record_at_another_commit", [s1, session(2, [], planned=["v1"], prior=s1, skipped=["v1"], commit=D)])
    refused("census_at_another_commit_than_its_session_record", [s1, session(2, ["v1"], planned=["v1"], prior=s1, commit=D,
                                                                            record_commit=C)])
    s1d = session(1, ["graded", "redesign"], exits={"v1-a1": RESOURCE})
    write(s1d / "v1-a1-exit.json", dict(RESOURCE, commit=D))
    refused("exit_record_of_an_unfinished_census_at_another_commit", [s1d])
    s1n = session(1, d32.CENSUSES)
    write(s1n / "session.json", {"session": 1, "censuses_planned": list(d32.CENSUSES), "prior_session_sha256": None})
    refused("session_1_must_name_the_screen_commit", [s1n])
    s1r = session(1, ["graded", "redesign"], skipped=["v1"], retry=["graded"])
    s1v = session(1, ["redesign"], skipped=["graded", "v1"])
    refused("second_session_must_be_session_2", [s1, session(1, ["v1"], planned=["v1"], prior=s1)])
    refused("first_directory_must_be_session_1", [session(2, ["v1"], planned=["v1"], prior=s1)])
    gi = copy.deepcopy(gr)
    gi["result"]["decision"].update(disposition="invalid", reasons=["nonfinite"])
    summaries["graded"] = gi
    s1i = session(1, ["graded", "v1", "redesign"])
    summaries["graded"] = gpass
    merged, _ = d32.combine([s1i], OFF, spec, names=fake_names)
    r = d32.decide(merged)
    check("invalid_graded_asks_for_the_repair", r["disposition"] == "invalid"
          and r["next_session"] == {"further": [], "repair_candidates": ["graded"]})
    refused("repair_rerun_must_keep_the_screen_commit", [s1i, session(2, ["graded"], planned=["graded"], prior=s1i, commit=D)])
    s2 = session(2, ["graded"], planned=["graded"], prior=s1i)
    merged, _ = d32.combine([s1i, s2], OFF, spec, names=fake_names)
    check("repair_rerun_at_the_screen_commit_completes", d32.decide(merged, False, False)["disposition"] == "pass")
    summaries["graded"] = gi
    s1iv = session(1, ["graded", "redesign"], exits={"v1-a1": FAILED})
    s1im = session(1, ["graded", "redesign"], skipped=["v1"])
    summaries["graded"] = gpass
    refused("two_repair_reruns_are_refused", [s1iv, session(2, ["graded", "v1"], planned=["graded", "v1"], prior=s1iv)])
    s2 = session(2, ["graded", "v1"], planned=["graded", "v1"], prior=s1im)
    merged, _ = d32.combine([s1im, s2], OFF, spec, names=fake_names)
    check("repair_and_further_census_together_at_the_screen_commit", d32.decide(merged, False, False)["disposition"] == "pass")
    summaries["graded"] = set_graded(gr, "fail", ["primary_below_threshold"])
    s1f = session(1, ["graded", "redesign"], skipped=["v1"])
    summaries["graded"] = gpass
    refused("no_session_2_after_a_decisive_failure", [s1f, session(2, ["v1"], planned=["v1"], prior=s1f)])
    rd_invalid = copy.deepcopy(rd)
    rd_invalid["result"]["decision"]["disposition"] = "invalid"
    summaries["redesign"] = rd_invalid
    s1x = session(1, d32.CENSUSES)
    summaries["redesign"] = rd
    refused("redesign_has_no_repair_allowance", [s1x, session(2, ["redesign"], planned=["redesign"], prior=s1x)])
    del rd_invalid["result"]["decision"]["uncertainty_option_qualifies"]
    r = d32.decide(census(valid(v1), valid(rd_invalid), valid(gpass)))
    check("invalid_redesign_is_not_comparable", r["secondary"] is None and r["secondary_concordance"] == "not_comparable")
    s1g = session(1, ["redesign"], exits={"graded-a1": RESOURCE, "graded-a2": RESOURCE, "v1-a1": RESOURCE})
    refused("one_retry_per_census_over_the_screen", [s1g, session(2, ["graded", "v1"], planned=["graded", "v1"], prior=s1g, retry=["graded"])])
    s2 = session(2, ["graded", "v1"], planned=["graded", "v1"], prior=s1g, retry=["v1"])
    merged, _ = d32.combine([s1g, s2], OFF, spec, names=fake_names)
    check("retry_unused_in_session_1_is_available_in_session_2", d32.decide(merged, False, False)["disposition"] == "pass")
    del s1r, s1v
    admission_controls(session, spec)
    on_pod_controls(session, s1g, session(1, d32.CENSUSES), s1f)


def admission_controls(session, spec):
    """Session 2 is admitted on session 1's off-pod adjudications, and its record binds that evidence."""
    def refused(name, call):
        try:
            call()
        except ValueError:
            PASSED.append(name)
        else:
            raise AssertionError(name)

    s1 = session(1, ["graded", "redesign"], skipped=["v1"], offpod=False)
    refused("admission_needs_offpod_adjudications_of_completed_runs", lambda: d32.admission(s1, fake_names, spec))
    s1 = session(1, ["redesign"], skipped=["v1"], exits={"graded-a1": COMPLETED})
    refused("admission_refuses_a_completed_run_adjudicated_nowhere", lambda: d32.admission(s1, fake_names, spec))
    s1 = session(1, ["graded", "redesign"], skipped=["v1"])
    (s1 / f"{OFF}graded.json").unlink()
    (s1 / f"{OFF}graded.failed").write_text("off-pod audit failed", encoding="utf-8")
    refused("admission_refuses_onpod_valid_but_offpod_failed", lambda: d32.admission(s1, fake_names, spec))
    s1 = session(1, ["graded", "redesign"], skipped=["v1"])
    (s1 / "adjudication-graded.json").unlink()
    (s1 / "adjudication-graded.failed").write_text("transient on-pod audit failure", encoding="utf-8")
    entries, evidence = d32.admission(s1, fake_names, spec)
    check("admission_accepts_an_onpod_failure_the_offpod_audit_passed_as_valid",
          evidence["status"]["graded"] == "valid" and evidence["accepted_onpod_failures"] == ["graded"]
          and d32.session2_plan_errors(entries, ["graded"]) and not d32.session2_plan_errors(entries, ["v1"]))
    check("admission_evidence_binds_every_adjudication_file", set(evidence["adjudications_sha256"]) == {
        "adjudication-graded.failed", "adjudication-redesign.json", f"{OFF}graded.json", f"{OFF}redesign.json"})
    s2 = session(2, ["v1"], planned=["v1"], prior=s1)
    merged, _ = d32.combine([s1, s2], OFF, spec, names=fake_names)
    check("two_session_decision_on_offpod_adjudications", d32.decide(merged, False, False)["disposition"] == "pass")
    refused("two_session_decision_refuses_the_onpod_prefix", lambda: d32.combine([s1, s2], "adjudication-", spec, names=fake_names))
    refused("session_2_without_admission_evidence", lambda: d32.combine(
        [s1, session(2, ["v1"], planned=["v1"], prior=s1, admit=False)], OFF, spec, names=fake_names))
    (s1 / f"{OFF}redesign.json").write_text((s1 / f"{OFF}redesign.json").read_text(encoding="utf-8") + "\n", encoding="utf-8")
    refused("admission_evidence_changed_after_session_2", lambda: d32.combine([s1, s2], OFF, spec, names=fake_names))


def on_pod_controls(session, s1g, s1_complete, s1_failed):
    """run_session's checks before any paid census: session-2 eligibility, leftovers and the clean commit."""
    import tempfile
    from types import SimpleNamespace
    import run_session as rs
    sys.path[:0] = [str(ROOT / "pilot/screen_olmo")]
    import olmo_profile
    spec = olmo_profile.SPEC_32B
    work = Path(tempfile.mkdtemp())

    def stops(name, call):
        try:
            call()
        except SystemExit as error:
            check(name, error.code == 2)
        else:
            raise AssertionError(name)

    prior = rs.prior_state(s1g, C, ["graded", "v1"], work, names=fake_names, spec=spec)
    check("on_pod_session_2_permitted_plan_binds_session_1", prior["sha256"] == d32.sha(s1g / "session.json")
          and prior["attempts_used"] == {"graded": 2, "v1": 1, "redesign": 1}
          and prior["admission"] == d32.admission(s1g, fake_names, spec)[1])
    stops("on_pod_refuses_rerunning_a_valid_census",
          lambda: rs.prior_state(s1g, C, ["redesign"], work, names=fake_names, spec=spec))
    stops("on_pod_refuses_another_commit",
          lambda: rs.prior_state(s1g, D, ["graded"], work, names=fake_names, spec=spec))
    stops("on_pod_refuses_a_session_after_a_complete_screen",
          lambda: rs.prior_state(s1_complete, C, ["v1"], work, names=fake_names, spec=spec))
    stops("on_pod_refuses_continuing_after_a_decisive_failure",
          lambda: rs.prior_state(s1_failed, C, ["v1"], work, names=fake_names, spec=spec))
    stops("on_pod_refuses_session_1_outputs_in_the_work_directory",
          lambda: rs.prior_state(s1g, C, ["graded"], s1g, names=fake_names, spec=spec))
    check("on_pod_empty_work_directory_has_no_leftovers", rs.leftovers(work, fake_names) == [])
    (work / "graded-a1.log").write_text("console", encoding="utf-8")
    check("on_pod_attempt_consoles_are_leftovers", rs.leftovers(work, fake_names) == ["graded-a1.log"])
    (work / "graded-a1.log").unlink()
    stops("on_pod_refuses_an_adjudication_prefix_option", lambda: rs.parse(
        ["2026-12-05T12:00:00Z", "2", "--prior", str(s1g), "--censuses", "v1", "--adjudication-prefix", "x-"]))
    check("on_pod_session_1_outputs_are_leftovers", set(rs.leftovers(s1g, fake_names)) >= {
        "session.json", "redesign-a1", "graded-a1-exit.json", "graded-a2-exit.json", "adjudication-redesign.json"})

    def git(dirty):
        def runner(cmd, **kw):
            out = C if cmd[1] == "rev-parse" else (" M pilot/x.py" if dirty else "")
            return SimpleNamespace(returncode=0, stdout=out + "\n", stderr="")
        return runner
    check("on_pod_clean_tree_gives_the_commit", rs.git_commit(runner=git(False)) == C)
    stops("on_pod_refuses_a_dirty_tree", lambda: rs.git_commit(runner=git(True)))


def runner_controls():
    import tempfile
    from datetime import datetime, timedelta, timezone
    from types import SimpleNamespace
    import run_session as rs
    start = datetime(2026, 12, 5, 9, 0, tzinfo=timezone.utc)
    envs = []

    def run(plan, fuse_hours=3.0, number=1, censuses=d32.CENSUSES, prior=None, preflight_rc=0, adjudication_rc=0):
        work, calls = Path(tempfile.mkdtemp()), []
        envs.clear()

        def runner(cmd, **kw):
            calls.append(cmd)
            envs.append(kw.get("env") or {})
            script = Path(cmd[2]).name
            if script == "cuda_preflight.py":
                return SimpleNamespace(returncode=preflight_rc, stdout="", stderr="")
            if script.startswith("launch_"):
                name = Path(cmd[3]).name
                census, attempt = name.rsplit("-a", 1)
                end = plan[census][int(attempt) - 1] if int(attempt) <= len(plan[census]) else "refuse"
                if end == "refuse":
                    return SimpleNamespace(returncode=1, stdout="", stderr="attempt refused")
                if end == "time":
                    return SimpleNamespace(returncode=1, stdout="", stderr=f"only 100 s remain before the export reserve; attempt {attempt} not started")
                write(work / f"{name}-exit.json", {"complete": COMPLETED, "resource": RESOURCE, "backstop": BACKSTOP,
                                                    "fail": FAILED}[end])
                return SimpleNamespace(returncode=0, stdout="{}", stderr="")
            if script.startswith("adjudicate_"):
                return SimpleNamespace(returncode=adjudication_rc, stdout='{"adjudicated": true}', stderr="warning")
            return SimpleNamespace(returncode=0, stdout='{"decision": true}', stderr="")

        session = rs.Session(work, "py", "model", start + timedelta(hours=fuse_hours), number, censuses, prior,
                             commit=C, runner=runner, clock=lambda: start, names=fake_names)
        code = session.run()
        record = json.loads((work / "session.json").read_text(encoding="utf-8"))
        return work, calls, code, record

    work, calls, code, record = run({"graded": ["complete"], "v1": ["resource", "complete"], "redesign": ["resource", "time"]})
    c = record["censuses"]
    check("runner_adjudicates_completed_censuses", code == 0 and c["graded"]["outcome"] == "adjudicated"
          and c["v1"] == {"attempts_used": 2, "final_attempt_end": "completed", "outcome": "adjudicated"}
          and json.loads((work / "adjudication-v1.json").read_text(encoding="utf-8")) == {"adjudicated": True})
    check("runner_records_a_resource_stop_without_adjudication", c["redesign"]["outcome"] == "resource_stop"
          and (work / "resource-redesign.json").exists() and not (work / "adjudication-redesign.json").exists()
          and not (work / "adjudication-redesign.failed").exists())
    check("runner_adjudicates_attempt_1_path", [x for x in calls if "adjudicate_pod.py" in x[2]][0][3].endswith("v1-a1"))
    check("runner_writes_the_session_1_decision", json.loads((work / "decision-onpod.json").read_text(encoding="utf-8")) == {"decision": True})
    check("runner_records_the_screen_commit", record["commit"] == C)
    check("runner_sets_deterministic_cublas_for_every_call", envs and all(
        e.get("CUBLAS_WORKSPACE_CONFIG") == ":4096:8" and e.get("IC_OLMO_CHECKPOINT") == CHECKPOINT32 for e in envs))
    work, calls, code, record = run({"graded": ["backstop"], "v1": ["fail"], "redesign": ["refuse"]})
    c = record["censuses"]
    check("runner_retries_after_a_backstop", c["graded"]["outcome"] == "resource_stop"
          and sum("launch_graded.py" in x[2] for x in calls) == 2)
    check("runner_leaves_a_failed_run_unadjudicated_and_fails", code == 1 and c["v1"]["outcome"] == "failed_unadjudicated"
          and not any("adjudicate_pod.py" in x[2] for x in calls))
    check("runner_does_not_retry_a_failed_attempt", sum("launch_pod.py" in x[2] for x in calls) == 1)
    check("runner_records_a_launcher_refusal_and_fails", c["redesign"]["outcome"] == "skipped"
          and json.loads((work / "skipped-redesign.json").read_text(encoding="utf-8"))["reason"] == "launcher_refused_attempt_1")
    work, calls, code, record = run({"graded": ["resource", "time"], "v1": ["complete"], "redesign": ["complete"]})
    g = record["censuses"]["graded"]
    check("runner_time_refusal_of_attempt_2_keeps_the_resource_stop", code == 0 and g["outcome"] == "resource_stop"
          and g["retry"]["attempt_2"] == "refused_for_time")
    work, calls, code, record = run({"graded": ["resource", "refuse"], "v1": ["complete"], "redesign": ["complete"]})
    g = record["censuses"]["graded"]
    check("runner_unexpected_attempt_2_launch_failure_fails_the_session", code == 1 and g["outcome"] == "resource_stop"
          and g["retry"]["attempt_2"] == "launch_failed")
    work, calls, code, record = run({n: ["complete"] for n in d32.CENSUSES}, fuse_hours=0.9)
    check("runner_scheduling_skip_runs_nothing", code == 0 and not [x for x in calls if "decide_olmo32.py" not in x[2]]
          and all(v["reason"] == "scheduling" for v in record["censuses"].values()))
    check("runner_scheduling_uses_measured_blocks", rs.required_seconds([]) == 3600
          and rs.required_seconds([1000.0, 3000.0]) == 1.5 * 3000.0 + 900)
    work, calls, code, record = run({n: ["complete"] for n in d32.CENSUSES}, preflight_rc=1)
    check("runner_preflight_failure_skips_and_fails", code == 1
          and all(v["reason"] == "cuda_preflight_failed" for v in record["censuses"].values()))
    work, calls, code, record = run({n: ["complete"] for n in d32.CENSUSES}, adjudication_rc=1)
    check("runner_adjudication_failure_is_kept_and_fails", code == 1 and (work / "adjudication-graded.failed").exists()
          and record["censuses"]["graded"]["outcome"] == "adjudication_failed")
    prior = {"sha256": "p" * 64, "attempts_used": {"graded": 2, "v1": 1, "redesign": 1}, "admission": {"evidence": 1}}
    work, calls, code, record = run({"graded": ["resource", "complete"], "v1": ["resource", "complete"]}, number=2,
                                    censuses=["graded", "v1"], prior=prior)
    check("runner_session_2_honours_the_spent_retry", record["censuses"]["graded"]["outcome"] == "resource_stop"
          and record["censuses"]["v1"]["outcome"] == "adjudicated" and record["prior_session_sha256"] == "p" * 64 and record["admission"] == {"evidence": 1}
          and not (work / "decision-onpod.json").exists() and "redesign" not in record["censuses"])
    for name, argv in (("fuse_without_offset", ["2026-12-05T12:00:00", "1"]), ("bad_fuse", ["noon", "1"]),
                       ("session_2_without_prior", ["2026-12-05T12:00:00Z", "2", "--censuses", "v1"]),
                       ("session_1_with_options", ["2026-12-05T12:00:00Z", "1", "--censuses", "v1"]),
                       ("unknown_session", ["2026-12-05T12:00:00Z", "3"])):
        try:
            rs.parse(argv)
        except SystemExit as error:
            check(f"runner_refuses_{name}", error.code == 2)
        else:
            raise AssertionError(f"runner_refuses_{name}")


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
    session_controls()
    runner_controls()
    preflight_and_entry_controls()
    print(json.dumps({"passed": len([p for p in PASSED if not p.startswith("(")]), "controls": PASSED}, indent=1))


if __name__ == "__main__":
    main()
