"""Decision table for the OLMo 3.1 32B screen (docs/olmo32-screen-v1.md), fixed before output.

The screen runs three frozen censuses unchanged on the 32B, in this order: the graded explicit-history contrast
(primary), the v1 capability screen (gate 1 gates; gates 2 and 3 descriptive) and the report-wording redesign
(secondary). Each child still records its own 7B-era disposition and next action; those strings are data only.

Inputs are authenticated before any result is read (`authenticate`): a census counts as valid only if its combined
adjudication passed, its manifest digest matches, the manifest names the pinned 32B model, revision and files and the
common clean run commit, its summary is the one the manifest binds, and its exit records carry the 32B selection.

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
Run: python -B pilot/olmo32_screen/decide_olmo32.py <session dir> [--adjudication-prefix adjudication-]
     [--further-session-used] [--repair-used] [--compare-7b <7B graded summary.json>]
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
CLOSE = "close_32b_screen_then_model_free_reassessment_no_automatic_successor"
ACTIONS = {
    "answer_channel_failed": CLOSE,
    "graded_instrument_failed": CLOSE,
    "graded_fail": CLOSE,
    "graded_nonspecific": CLOSE,
    "invalid": "reproduce_fault_then_the_screens_single_reviewed_repair_rerun_of_the_affected_census_via_orchestrator",
    "incomplete": "the_screens_single_further_session_for_unfinished_censuses_only_via_orchestrator",
    "closed_allowance_exhausted": CLOSE,
    "pass": "staged_candidate_readout_development_on_32b_toward_verified_histories_each_stage_a_costed_request",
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

def launcher_names(census):
    """Attempt and preflight names of a census under the 32B selection, read from its frozen launcher."""
    if os.environ.get("IC_OLMO_CHECKPOINT") != CHECKPOINT_32B:
        raise SystemExit("run with IC_OLMO_CHECKPOINT=olmo3.1-32b-instruct")
    paths = [ROOT / p for p in ("pilot/screen_olmo", "pilot/report_redesign", "pilot/graded_contrast", "pilot/screen",
                                "pilot")]
    sys.path[:0] = [str(p) for p in paths if str(p) not in sys.path]
    module = __import__(LAUNCHERS[census])
    return [a.name for a in module.ATTEMPTS], module.PREFLIGHT_NAME


def authenticate(session, census, attempts, prefix, spec, commit=None):
    """Status of one census: valid (with its summary), invalid or missing, with the evidence used."""
    session = Path(session)
    adjudication, failed = session / f"{prefix}{census}.json", session / f"{prefix}{census}.failed"
    if failed.exists():
        return {"status": "invalid", "detail": f"adjudication failed ({failed.name})", "summary": None}
    if not adjudication.exists():
        exits = [session / f"{a}-exit.json" for a in attempts if (session / f"{a}-exit.json").exists()]
        if (session / f"skipped-{census}.json").exists():
            return {"status": "missing", "detail": "not started: refused for time or failed preflight", "summary": None}
        if not exits:
            return {"status": "missing", "detail": "not run", "summary": None}
        last = json.loads(exits[-1].read_text(encoding="utf-8"))
        if last.get("exit_code") == 75 and last.get("timed_out") is False:
            return {"status": "missing", "detail": "resource stop", "summary": None}
        return {"status": "invalid", "detail": f"exit {last.get('exit_code')} without adjudication", "summary": None}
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
                      "summary": sha(output / "summary.json")}, "commit": manifest.get("git_commit")}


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
    if redesign["status"] != "valid" or not secondary(redesign["summary"])["format_control_qualifies"]:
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
    return {"disposition": disposition, "next_action": ACTIONS[disposition], "reasons": reasons,
            "census_status": {n: census[n]["status"] for n in CENSUSES},
            "secondary": sec, "secondary_concordance": concordance(g, r),
            "descriptive": {"v1_dispositions": v["summary"]["result"]["decision"]["dispositions"] if v["status"] == "valid" else None,
                            "v1_invalid_gates": v["summary"]["result"]["decision"]["computational_invalid_gates"] if v["status"] == "valid" else None,
                            "graded_controls": graded.get("controls") if graded else None}}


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
    session = Path(argv[0])
    prefix = argv[argv.index("--adjudication-prefix") + 1] if "--adjudication-prefix" in argv else "adjudication-"
    spec = spec_32b()
    census, commits = {}, set()
    for name in CENSUSES:
        attempts, _ = launcher_names(name)
        census[name] = authenticate(session, name, attempts, prefix, spec)
        if census[name]["status"] == "valid":
            commits.add(census[name]["commit"])
    if len(commits) > 1:
        raise ValueError(f"censuses ran at different commits: {sorted(commits)}")
    out = {"table": "olmo32-screen-v1", "addendum_sha256": sha(ADDENDUM), "decision_code_sha256": sha(__file__),
           "run_commit": next(iter(commits), None),
           "inputs": {n: {k: census[n].get(k) for k in ("status", "detail", "bound")} for n in CENSUSES},
           "decision": decide(census, "--further-session-used" not in argv, "--repair-used" not in argv)}
    if "--compare-7b" in argv and census["graded"]["status"] == "valid":
        seven = json.loads(Path(argv[argv.index("--compare-7b") + 1]).read_text(encoding="utf-8"))
        out["comparison_with_7b_descriptive"] = compare(census["graded"]["summary"], seven)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
