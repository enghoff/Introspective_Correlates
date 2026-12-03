"""Decision table for the OLMo 3.1 32B screen (docs/olmo32-screen-v1.md), fixed before output.

The screen runs three frozen censuses unchanged on the 32B, in this order: the graded explicit-history contrast
(primary), the v1 capability screen (gate 1 gates; gates 2 and 3 descriptive) and the report-wording redesign
(secondary). Each child still records its own 7B-era disposition and next action; those strings are data only.

Inputs are authenticated before any result is read (`authenticate`): a census counts as valid only if its combined
adjudication passed, its manifest digest matches, the manifest names the pinned 32B model, revision and files and the
common clean run commit, its summary is the one the manifest binds, and its exit records carry the 32B selection.
A census without an adjudication record is classed from its last exit record by the adjudicators' own resource-only
rule (`end_of`): a resource-only stop is missing; any other end, or a completed run whose adjudication failed, is
invalid; a census never started is missing.

Cumulative limits (`combine`, `session2_plan_errors`): at most two sessions, both at the one screen commit that
session 1's record names; every exit record and manifest must carry it. Session 2 binds session 1's record by digest, is
permitted only while session 1's decision is invalid or incomplete, and may run only censuses session 1 left missing
(the further session) and at most one graded or v1 census session 1 left invalid (the repair rerun, unchanged at the
same commit). A census valid in session 1 is kept and never rerun, and each census has one resource-only retry over the
whole screen. After session 2 both allowances are spent. A fault that needs a code change is outside this screen.
Session 2 is admitted (`admission`) on session 1's off-pod adjudications (OFFPOD_PREFIX), which must exist for every
census whose final attempt completed. A disagreement with the on-pod adjudications is accepted only where the off-pod
one passed and the on-pod one failed (the census is then valid and never rerun); any other disagreement stops admission.
Session 2's record carries that admission evidence, and a two-session decision, made on the off-pod adjudications,
recomputes it and refuses any difference.

Rows of `decide`, checked in order:
1. a valid decisive failure: v1 gate 1 fails (semantic or format-limited) -> answer_channel_failed; otherwise the
   graded census is instrument_failed, fail or nonspecific -> graded_instrument_failed, graded_fail,
   graded_nonspecific. A decisive failure closes the screen whatever the other censuses show;
2. the graded census or v1 gate 1 invalid -> invalid while the screen's single repair rerun is unused, else
   closed_allowance_exhausted;
3. the graded census or v1 missing (resource stop, refused for time, or not run) -> incomplete while the single
   further session is unused, else closed_allowance_exhausted;
4. otherwise -> pass.
Invalidity confined to v1 gates 2 or 3 is descriptive. The redesign never changes the disposition; its self wording
is the secondary readout, compared with the primary only where both are qualified results.
Run: python -B pilot/olmo32_screen/decide_olmo32.py <session-1 dir> [<session-2 dir>]
     [--adjudication-prefix adjudication-] [--compare-7b <7B graded summary.json>]
"""

from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import random
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ADDENDUM = ROOT / "docs/olmo32-screen-v1.md"
CHECKPOINT_32B = "olmo3.1-32b-instruct"
CENSUSES = ("graded", "v1", "redesign")
SCHEMAS = {"graded": "graded-contrast-manifest-v1", "v1": "capability-screen-manifest-v1",
           "redesign": "report-wording-redesign-manifest-v1"}
LAUNCHERS = {"graded": "launch_graded", "v1": "launch_pod", "redesign": "launch_redesign"}
ADJUDICATORS = {"graded": "adjudicate_graded", "v1": "adjudicate_pod", "redesign": "adjudicate_redesign"}
REPAIRABLE = ("graded", "v1")
ONPOD_PREFIX, OFFPOD_PREFIX = "adjudication-", "offpod-adjudication-"
# Next actions follow the probe-first sprint plan (docs/sprint-probe-first-v1.md), fixed before any 32B output.
UNQUALIFIED = "close_32b_screen_graded_readout_unqualified_sprint_continues_with_probe_first_histories"
ACTIONS = {
    "answer_channel_failed": "close_32b_screen_and_the_sprint_no_other_checkpoint",
    "graded_instrument_failed": UNQUALIFIED,
    "graded_fail": UNQUALIFIED,
    "graded_nonspecific": UNQUALIFIED,
    "invalid": "reproduce_fault_off_pod_then_if_it_does_not_reproduce_the_screens_single_unchanged_rerun_at_the_screen_commit_via_orchestrator",
    "incomplete": "the_screens_single_further_session_for_unfinished_censuses_only_via_orchestrator",
    "closed_allowance_exhausted": "close_32b_screen_sprint_continues_with_probe_first_histories_if_gate1_was_not_failed",
    "pass": "graded_contrast_is_the_candidate_report_readout_sprint_continues_with_probe_first_histories",
}
GRADED = {"instrument_failed": "graded_instrument_failed", "fail": "graded_fail", "nonspecific": "graded_nonspecific"}
BOOTSTRAP, SEED, TAIL = 10_000, 1729, 0.025


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def spec_32b():
    sys.path[:0] = [str(ROOT / "pilot/screen_olmo")]
    import olmo_profile
    return olmo_profile.SPEC_32B


# ---------------------------------------------------------------- authentication of census artifacts

def add_paths():
    paths = [ROOT / p for p in ("pilot/screen_olmo", "pilot/report_redesign", "pilot/graded_contrast", "pilot/screen",
                                "pilot")]
    sys.path[:0] = [str(p) for p in paths if str(p) not in sys.path]


def launcher_names(census):
    """Attempt and preflight names of a census under the 32B selection, read from its frozen launcher."""
    if os.environ.get("IC_OLMO_CHECKPOINT") != CHECKPOINT_32B:
        raise SystemExit("run with IC_OLMO_CHECKPOINT=olmo3.1-32b-instruct")
    add_paths()
    module = __import__(LAUNCHERS[census])
    return [a.name for a in module.ATTEMPTS], module.PREFLIGHT_NAME


def end_of(record, census):
    """How an attempt ended, by the census adjudicator's resource-only rule: completed, resource_only or failed."""
    stops = record.get("stop_records") or {}
    if record.get("exit_code") == 0 and record.get("timed_out") is False and not stops:
        return "completed"
    add_paths()
    adj = __import__(ADJUDICATORS[census])
    if "guard-fault.json" in stops:
        return "failed"
    resource_exit = (record.get("exit_code") == adj.pod_guard.RESOURCE_EXIT and record.get("timed_out") is False
                     and "resource-stop.json" in stops and adj.resource_breach(stops["resource-stop.json"]))
    backstop = (record.get("timed_out") is True and record.get("exit_code") != 0
                and record.get("elapsed_seconds", 0.0) >= record.get("timeout_seconds", float("inf")) - adj.CLOCK_SLACK)
    return "resource_only" if resource_exit or backstop else "failed"


def authenticate(session, census, attempts, prefix, spec, commit=None):
    """Status of one census: valid (with its summary), invalid or missing, with the evidence used."""
    session = Path(session)
    adjudication, failed = session / f"{prefix}{census}.json", session / f"{prefix}{census}.failed"
    exits = [session / f"{a}-exit.json" for a in attempts if (session / f"{a}-exit.json").exists()]
    used = len(exits)
    if commit is not None:
        for path in exits:
            if json.loads(path.read_text(encoding="utf-8")).get("commit") != commit:
                raise ValueError(f"{census}: {path.name} ran at another commit than the session's")
    if not adjudication.exists():
        if exits:
            last = json.loads(exits[-1].read_text(encoding="utf-8"))
            end = end_of(last, census)
            if end == "resource_only":
                return {"status": "missing", "detail": f"resource-only stop on attempt {used}", "summary": None,
                        "attempts_used": used}
            if end == "completed":
                detail = "completed run whose adjudication failed" if failed.exists() else "completed run not adjudicated"
            else:
                detail = f"attempt {used} ended without completing (exit {last.get('exit_code')})"
            return {"status": "invalid", "detail": detail, "summary": None, "attempts_used": used}
        if failed.exists():
            return {"status": "invalid", "detail": "adjudication failed without an exit record", "summary": None,
                    "attempts_used": 0}
        if (session / f"skipped-{census}.json").exists():
            reason = json.loads((session / f"skipped-{census}.json").read_text(encoding="utf-8")).get("reason")
            return {"status": "missing", "detail": f"not started: {reason}", "summary": None, "attempts_used": 0}
        return {"status": "missing", "detail": "not run", "summary": None, "attempts_used": 0}
    record = json.loads(adjudication.read_text(encoding="utf-8"))
    audit, external = record["scientific_audit"], record["external"]
    output = session / attempts[external["final_attempt"] - 1]
    manifest = json.loads((output / "manifest.json").read_text(encoding="utf-8"))
    sig = manifest["signature"]
    problems = []
    if audit.get("status") != "completed" or audit.get("evidence_kind") != "language_model_run":
        problems.append("audit not completed on language-model evidence")
    if audit.get("manifest_sha256") != sha(output / "manifest.json"):
        problems.append("manifest digest differs from the audited one")
    if manifest.get("schema") != SCHEMAS[census]:
        problems.append("wrong census schema")
    if sig.get("model") != spec["model"] or sig.get("revision") != spec["revision"] or sig.get("model_files_sha256") != spec["files"]:
        problems.append("manifest does not name the pinned 32B checkpoint")
    if manifest.get("working_tree_dirty") is not False or (commit is not None and manifest.get("git_commit") != commit):
        problems.append("run commit differs or tree dirty")
    if manifest["files"].get("summary.json") != sha(output / "summary.json"):
        problems.append("summary is not the one the manifest binds")
    for name, digest in external.get("exit_records_sha256", {}).items():
        if not (session / name).exists() or sha(session / name) != digest:
            problems.append(f"exit record {name} changed")
        elif json.loads((session / name).read_text(encoding="utf-8"))["environment"]["child_env"].get(
                "IC_OLMO_CHECKPOINT") != CHECKPOINT_32B:
            problems.append(f"exit record {name} does not carry the 32B selection")
    if not external.get("exit_records_sha256"):
        problems.append("no exit record bound")
    if problems:
        raise ValueError(f"{census}: " + "; ".join(problems))
    return {"status": "valid", "detail": "authenticated", "summary": json.loads((output / "summary.json").read_text(encoding="utf-8")),
            "bound": {"adjudication": sha(adjudication), "manifest": sha(output / "manifest.json"),
                      "summary": sha(output / "summary.json")}, "commit": manifest.get("git_commit"),
            "attempts_used": used}


# ---------------------------------------------------------------- the decision table

def secondary(redesign):
    """The redesign's self wording: categorical reporting, and the uncertainty option as a conjunction with it."""
    r = redesign["result"]
    categorical = bool(r["reports"]["self"]["passes"]) and bool(r["format_controls"]["self"]["passes"])
    cannot_tell = bool(r["decision"]["uncertainty_option_qualifies"]["self"])
    return {"format_control_qualifies": bool(r["format_controls"]["self"]["passes"]),
            "categorical_report_qualifies": categorical,
            "cannot_tell_criterion_met": cannot_tell,
            "uncertainty_option_qualifies": categorical and cannot_tell,
            "self_format_control": r["format_controls"]["self"]["correct"],
            "self_by_condition": r["reports"]["self"]["by_condition"],
            "redesign_disposition_as_recorded": r["decision"]["disposition"]}


def concordance(graded, redesign):
    """Agreement of the secondary with the primary graded qualification, only where both are qualified results."""
    if graded["status"] != "valid" or graded["summary"]["result"]["decision"]["disposition"] not in ("pass", "fail", "nonspecific"):
        return "not_comparable"
    if (redesign["status"] != "valid" or redesign["summary"]["result"]["decision"]["disposition"] == "invalid"
            or not secondary(redesign["summary"])["format_control_qualifies"]):
        return "not_comparable"
    primary = graded["summary"]["result"]["decision"]["disposition"] == "pass"
    return "agree" if secondary(redesign["summary"])["categorical_report_qualifies"] == primary else "disagree"


def decide(census, further_session_available=True, repair_available=True):
    """census: {name: {"status": "valid"|"invalid"|"missing", "summary": dict or None, ...}} for the three censuses."""
    g, v, r = census["graded"], census["v1"], census["redesign"]
    gate1 = None
    v1_invalid = v["status"] == "invalid"
    if v["status"] == "valid":
        dec = v["summary"]["result"]["decision"]
        if "gate1" in dec["computational_invalid_gates"]:
            v1_invalid = True
        else:
            gate1 = dec["dispositions"]["gate1"]
    graded = g["summary"]["result"]["decision"] if g["status"] == "valid" else None
    if graded is not None and graded["disposition"] not in (*GRADED, "pass", "invalid"):
        raise ValueError(f"unexpected graded disposition {graded['disposition']!r}")
    graded_invalid = g["status"] == "invalid" or (graded is not None and graded["disposition"] == "invalid")
    reasons = []
    if gate1 is not None and gate1 != "pass":
        disposition, reasons = "answer_channel_failed", [f"gate1_{gate1}"]
    elif graded is not None and graded["disposition"] in GRADED:
        disposition, reasons = GRADED[graded["disposition"]], list(graded["reasons"])
    elif v1_invalid or graded_invalid:
        reasons = [n for n, bad in (("v1_gate1", v1_invalid), ("graded", graded_invalid)) if bad]
        disposition = "invalid" if repair_available else "closed_allowance_exhausted"
    elif v["status"] == "missing" or g["status"] == "missing":
        reasons = [n for n in ("graded", "v1") if census[n]["status"] == "missing"]
        disposition = "incomplete" if further_session_available else "closed_allowance_exhausted"
    else:
        disposition = "pass"
    sec = secondary(r["summary"]) if r["status"] == "valid" and r["summary"]["result"]["decision"]["disposition"] != "invalid" else None
    effective = {n: effective_status(n, census[n]) for n in CENSUSES}
    next_session = ({"further": [n for n in CENSUSES if effective[n] == "missing"],
                     "repair_candidates": [n for n in REPAIRABLE if effective[n] == "invalid"]}
                    if disposition in ("invalid", "incomplete") else None)
    return {"disposition": disposition, "next_action": ACTIONS[disposition], "reasons": reasons,
            "census_status": {n: census[n]["status"] for n in CENSUSES}, "effective_status": effective,
            "next_session": next_session,
            "secondary": sec, "secondary_concordance": concordance(g, r),
            "descriptive": {"v1_dispositions": v["summary"]["result"]["decision"]["dispositions"] if v["status"] == "valid" else None,
                            "v1_invalid_gates": v["summary"]["result"]["decision"]["computational_invalid_gates"] if v["status"] == "valid" else None,
                            "graded_controls": graded.get("controls") if graded else None}}


def effective_status(name, entry):
    """valid, invalid or missing, counting a valid census whose own decision-relevant computation is invalid as invalid."""
    if entry["status"] != "valid":
        return entry["status"]
    dec = entry["summary"]["result"]["decision"]
    if name == "v1":
        return "invalid" if "gate1" in dec["computational_invalid_gates"] else "valid"
    return "invalid" if dec["disposition"] == "invalid" else "valid"


def read_session(directory):
    path = Path(directory) / "session.json"
    return json.loads(path.read_text(encoding="utf-8")), sha(path)


def adjudication_files(directory):
    """Digests of every on- and off-pod adjudication record in a session directory."""
    directory = Path(directory)
    return {p.name: sha(p) for p in sorted(directory.iterdir())
            if p.name.startswith((ONPOD_PREFIX, OFFPOD_PREFIX)) and p.suffix in (".json", ".failed")}


def admission(prior_dir, names, spec):
    """Session 1's authoritative entries and the admission evidence for a session 2; ValueError if not admissible."""
    prior_dir = Path(prior_dir)
    off, _ = combine([prior_dir], OFFPOD_PREFIX, spec, names=names)
    on, _ = combine([prior_dir], ONPOD_PREFIX, spec, names=names)
    problems, accepted = [], []
    for name in CENSUSES:
        attempts, _ = names(name)
        exits = [prior_dir / f"{a}-exit.json" for a in attempts if (prior_dir / f"{a}-exit.json").exists()]
        completed = bool(exits) and end_of(json.loads(exits[-1].read_text(encoding="utf-8")), name) == "completed"
        has_off = any((prior_dir / f"{OFFPOD_PREFIX}{name}{s}").exists() for s in (".json", ".failed"))
        if completed and not has_off:
            problems.append(f"{name}: no off-pod adjudication of a completed run")
        a, b = effective_status(name, on[name]), effective_status(name, off[name])
        if a != b:
            transient = (b == "valid" and a == "invalid" and (prior_dir / f"{ONPOD_PREFIX}{name}.failed").exists()
                         and not (prior_dir / f"{ONPOD_PREFIX}{name}.json").exists())
            if transient:
                accepted.append(name)
            else:
                problems.append(f"{name}: on-pod {a} but off-pod {b}; unresolved disagreement")
    if problems:
        raise ValueError("session 2 is not admissible: " + "; ".join(problems))
    record, digest = read_session(prior_dir)
    evidence = {"session_1_sha256": digest, "adjudication_prefix": OFFPOD_PREFIX,
                "adjudications_sha256": adjudication_files(prior_dir),
                "status": {n: effective_status(n, off[n]) for n in CENSUSES},
                "accepted_onpod_failures": accepted}
    return off, evidence


def session2_plan_errors(first_entries, planned):
    """Why a session 2 planning these censuses is not permitted after session 1's authenticated entries ([] if it is)."""
    decision = decide(first_entries)
    if decision["disposition"] not in ("invalid", "incomplete"):
        return [f"session 1 closed the screen ({decision['disposition']}); no further session"]
    allowed = decision["next_session"]
    errors = [] if planned else ["session 2 plans no census"]
    for name in planned:
        if first_entries[name]["status"] == "valid" and effective_status(name, first_entries[name]) == "valid":
            errors.append(f"{name} was valid in session 1 and is never rerun")
        elif name not in allowed["further"] and name not in allowed["repair_candidates"]:
            errors.append(f"{name} has no allowance: neither missing nor a repairable invalid census")
    repairs = [n for n in planned if n in allowed["repair_candidates"]]
    if len(repairs) > 1:
        errors.append(f"more than one repair rerun: {repairs}")
    return errors


def is_commit(value):
    return isinstance(value, str) and len(value) == 40 and all(c in "0123456789abcdef" for c in value)


def combine(directories, prefix, spec, names=launcher_names):
    """Authenticate every census of each session and apply the cumulative limits; return the census used per name."""
    if not 1 <= len(directories) <= 2:
        raise ValueError("one or two sessions")
    records = [read_session(d) for d in directories]
    if records[0][0].get("session") != 1 or records[0][0].get("censuses_planned") != list(CENSUSES):
        raise ValueError("the first directory must be session 1, which plans every census")
    commit = records[0][0].get("commit")
    if not is_commit(commit):
        raise ValueError("session 1's record names no full screen commit")
    sessions = []
    for (record, digest), directory in zip(records, directories):
        if record.get("commit") != commit:
            raise ValueError(f"session {record.get('session')} ran at {record.get('commit')}, not the screen commit {commit}")
        entries = {}
        for name in record["censuses_planned"]:
            attempts, _ = names(name)
            entries[name] = authenticate(directory, name, attempts, prefix, spec, commit=commit)
        sessions.append({"directory": str(directory), "session_sha256": digest, "entries": entries,
                         "commit": commit, "planned": record["censuses_planned"]})
    merged = dict(sessions[0]["entries"])
    if len(sessions) == 2:
        second, (record2, _) = sessions[1], records[1]
        if record2.get("session") != 2 or record2.get("prior_session_sha256") != sessions[0]["session_sha256"]:
            raise ValueError("session 2 must bind session 1's record by digest")
        if prefix != OFFPOD_PREFIX:
            raise ValueError("a two-session decision is made on the off-pod adjudications")
        if record2.get("admission") != admission(directories[0], names, spec)[1]:
            raise ValueError("session 2's admission evidence differs from session 1's adjudications")
        errors = session2_plan_errors(sessions[0]["entries"], second["planned"])
        if errors:
            raise ValueError("session 2 was not permitted: " + "; ".join(errors))
        for name in second["planned"]:
            if sessions[0]["entries"][name]["attempts_used"] >= 2 and second["entries"][name]["attempts_used"] >= 2:
                raise ValueError(f"{name} used its one resource-only retry in both sessions")
        merged.update(second["entries"])
    return merged, sessions


# ---------------------------------------------------------------- descriptive comparison with the 7B

def bootstrap(values, seed=SEED, draws=BOOTSTRAP):
    rng = random.Random(seed)
    n = len(values)
    means = sorted(sum(values[rng.randrange(n)] for _ in range(n)) / n for _ in range(draws))
    k = int(TAIL * draws)
    return means[k], means[draws - 1 - k]


def compare(graded32, graded7, names=("primary", "low_overlap", "decoy_interaction", "conflict_interaction")):
    """Families usable in both censuses: 32B minus 7B, paired by family id, family-bootstrap interval."""
    common = sorted(set(graded32["result"]["usable_families"]) & set(graded7["result"]["usable_families"]))
    out = {"families": common}
    for name in names:
        a = graded32["result"]["contrasts"][name]["per_family"]
        b = graded7["result"]["contrasts"][name]["per_family"]
        diffs = [a[f] - b[f] for f in common]
        lower, upper = bootstrap(diffs) if diffs else (None, None)
        out[name] = {"mean_32b": sum(a[f] for f in common) / len(common) if common else None,
                     "mean_7b": sum(b[f] for f in common) / len(common) if common else None,
                     "mean_difference": sum(diffs) / len(diffs) if diffs else None, "lower": lower, "upper": upper}
    return out


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    options = {"--adjudication-prefix": "adjudication-", "--compare-7b": None}
    directories, i = [], 0
    while i < len(argv):
        if argv[i] in options:
            options[argv[i]] = argv[i + 1]
            i += 2
        elif argv[i].startswith("--"):
            raise SystemExit(f"unknown option {argv[i]}")
        else:
            directories.append(Path(argv[i]))
            i += 1
    census, sessions = combine(directories, options["--adjudication-prefix"], spec_32b())
    available = len(sessions) == 1
    out = {"table": "olmo32-screen-v1", "addendum_sha256": sha(ADDENDUM), "decision_code_sha256": sha(__file__),
           "sessions": [{"directory": s["directory"], "session_sha256": s["session_sha256"], "run_commit": s["commit"],
                         "inputs": {n: {k: e.get(k) for k in ("status", "detail", "bound", "attempts_used")}
                                    for n, e in s["entries"].items()}} for s in sessions],
           "decision": decide(census, available, available)}
    if options["--compare-7b"] and census["graded"]["status"] == "valid":
        seven = json.loads(Path(options["--compare-7b"]).read_text(encoding="utf-8"))
        out["comparison_with_7b_descriptive"] = compare(census["graded"]["summary"], seven)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
