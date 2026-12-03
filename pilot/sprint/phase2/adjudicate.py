"""Adjudication of a Phase 2 attempt (addendum v3, docs/sprint-phase2-v3.md, on v2 and v1 revision 4). An attempt under
v1 or v2 is adjudicated from a checkout of its own frozen commit (09674e2, c1f6edc), as the freeze binding requires.

An attempt directory holds the pod script's provenance and step records (commit.txt, gpu.csv, pip-freeze.txt,
steps.tsv, step logs, SHA256SUMS) and, in session/, the session's scientific outputs written by phase2.py.

1. Execution audit (is this the frozen experiment, completely and correctly run?):
   - freeze binding: the commit given with --frozen exists; the session's recorded commit and commit.txt equal it; the
     sources that define the measurement and the decisions (CODE) are, in this checkout, identical to that commit's,
     so the decisions below are recomputed with the frozen rules; the material at that commit has the session's
     recorded digest and equals the material given;
   - SHA256SUMS present and verified, with no unlisted file (off-pod; on the pod this check runs before it exists);
   - the model revision and every file digest equal SPEC_32B, on 64 layers; the tree was clean;
   - steps.tsv: exactly one record each of commit, gpu, pip and phase2, all with exit 0, and (off-pod) exactly one
     adjudicate-onpod record, whose exit code is reported; no other steps; provenance files present and non-empty;
   - chronology: session start, model verification, the time of exactly the stages the decisions run, and the end,
     well formed and in nondecreasing order;
   - ledgers: every row bound to the frozen material (family digest, prefix text, chosen variant, neutral sentence);
     every expected row present exactly once, with no duplicates and no extra rows; every result complete and well
     formed (two questions, each with both option orders, finite margins equal to their mean, label masses in [0, 1];
     every reading, anchor, clue, donor history and probe layer; every probe record complete, its score present even
     where it is legitimately None); the exploration and validation ledgers exist exactly when the decisions run
     those steps.
   - roles lock (v2): the session applied exactly the roles lock present at the frozen commit, if any.
   - induction (v3): the session records the masked-context induction and the frozen null context, and every history
     row carries that null context and its word's span length from the frozen table (masked-spans.json).
2. Decisions: the eligibility decision, roles check, selection, verdict and disposition recomputed from the ledgers with rules.py
   and compared with the session's own files (exact JSON equality after a round trip), on well-formed ledgers only.

Any failed check, and any error while reading or recomputing, makes the attempt invalid (disposition "invalid"),
which is distinct from a scientific failure; the result file is written in every case.
Writes <attempt>/<name> (default adjudication-offpod.json) and exits 1 unless the attempt passes.
Usage: python -B pilot/sprint/phase2/adjudicate.py <attempt dir> <material json> --frozen <commit> [--onpod] [--name NAME]
  --onpod: the pod's own check, run before SHA256SUMS and its own step record exist; the off-pod run is authoritative.
"""

from __future__ import annotations

import argparse
from collections import defaultdict
import hashlib
import json
import math
from pathlib import Path
import re
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(HERE), str(HERE.parent), str(ROOT / "pilot/screen_olmo")]
from harness import digest  # noqa: E402
from explore_histories import NEUTRAL, probe_layers  # noqa: E402
import rules  # noqa: E402
from phase2 import families_for  # noqa: E402
from masked import NULL_CONTEXT, expected_spans  # noqa: E402

SPANS = expected_spans()

MATERIAL_PATH = "pilot/sprint/phase2/phase2-material-v1.json"
ROLES_LOCK_PATH = "pilot/sprint/phase2/roles-lock.json"
CODE = ["pilot/sprint/phase2/rules.py", "pilot/sprint/phase2/phase2.py", "pilot/sprint/phase2/adjudicate.py",
        "pilot/sprint/phase2/masked.py", "pilot/sprint/phase2/masked-spans.json",
        "pilot/sprint/phase2/run_phase2.sh", "pilot/sprint/harness.py", "pilot/sprint/explore_histories.py",
        "pilot/screen_olmo/olmo_profile.py", "pilot/screen_olmo/run_screen_olmo.py"]
PROVENANCE = {"commit": "commit.txt", "gpu": "gpu.csv", "pip": "pip-freeze.txt"}
STEPS_HEADER = ["step", "exit", "start_utc", "end_utc", "seconds"]
READINGS = ("pre", "preN", "postN0", "postN1")
UTC = re.compile(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ")


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def ledger(path):
    p = Path(path)
    return [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()] if p.exists() else None


def roundtrip(value):
    return json.loads(json.dumps(value))


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, stderr=subprocess.DEVNULL)


def lf(data):
    return data.replace(b"\r\n", b"\n")


# ---------------------------------------------------------------------------------------------------- result form

def finite(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x)


def answer_ok(b):
    """One question: both option orders, finite, the margin their mean, the label mass a probability."""
    return (isinstance(b, dict) and isinstance(b.get("by_order"), list) and len(b["by_order"]) == 2
            and all(finite(v) for v in b["by_order"]) and finite(b.get("margin"))
            and abs(b["margin"] - sum(b["by_order"]) / 2) <= 1e-9 * max(1.0, abs(b["margin"]))
            and finite(b.get("label_mass")) and 0.0 <= b["label_mass"] <= 1.0 + 1e-3)


def answers_ok(x):
    """Both comprehension questions."""
    return isinstance(x, list) and len(x) == 2 and all(answer_ok(b) for b in x)


def score_ok(s):
    """A probe score: finite, or None where the harness records an undefined score (coincident prototypes)."""
    return s is None or finite(s)


def probe_record_ok(p):
    """One probe reading as the harness writes it: score, both cosines and the prototype cosine, all present."""
    return (isinstance(p, dict) and set(p) == {"score", "cosines", "prototype_cosine"} and score_ok(p["score"])
            and isinstance(p["cosines"], list) and len(p["cosines"]) == 2 and all(finite(c) for c in p["cosines"])
            and finite(p["prototype_cosine"]))


def two_by_two(x, ok):
    """Two senses, two items each (anchors, donor histories)."""
    return (isinstance(x, list) and len(x) == 2
            and all(isinstance(g, list) and len(g) == 2 and all(ok(i) for i in g) for g in x))


def layer_map(x, layers, ok):
    return isinstance(x, dict) and set(x) == {str(l) for l in layers} and all(ok(v) for v in x.values())


def screen_family_ok(result, layers):
    return (isinstance(result, dict) and set(result) == {"prototype_separation", "anchors"}
            and layer_map(result["prototype_separation"], layers, finite) and two_by_two(result["anchors"], answers_ok))


def screen_prefix_ok(result, layers):
    def donor(d):
        return (isinstance(d, dict) and set(d) == {"behaviour", "probe"} and answers_ok(d["behaviour"])
                and layer_map(d["probe"], layers, score_ok))
    return (isinstance(result, dict) and set(result) == {"pre", "boundary", "post", "donors"}
            and answers_ok(result["pre"]) and answers_ok(result["boundary"])
            and isinstance(result["post"], list) and len(result["post"]) == 2 and all(answers_ok(p) for p in result["post"])
            and two_by_two(result["donors"], donor))


def history_ok(result, layers):
    def reading(r):
        return (isinstance(r, dict) and set(r) == {"probe", "behaviour"} and answers_ok(r["behaviour"])
                and layer_map(r["probe"], layers, probe_record_ok))
    return isinstance(result, dict) and set(result) == set(READINGS) and all(reading(result[w]) for w in READINGS)


# ---------------------------------------------------------------------------------------------------- audit parts

def sums_ok(out):
    sums = out / "SHA256SUMS"
    if not sums.exists():
        return None
    listed = set()
    for line in sums.read_text(encoding="utf-8").splitlines():
        want, name = line.split(maxsplit=1)
        name = name.lstrip("*").removeprefix("./")
        listed.add(name)
        if not (out / name).is_file() or hashlib.sha256((out / name).read_bytes()).hexdigest() != want:
            return False
    present = {p.relative_to(out).as_posix() for p in out.rglob("*") if p.is_file()}
    unlisted = present - listed - {"SHA256SUMS"} - {p for p in present if p.startswith("adjudication-offpod")}
    return not unlisted


def step_records(root, onpod, problems):
    path = root / "steps.tsv"
    if not path.exists():
        problems.append("steps.tsv missing")
        return {}
    lines = path.read_text(encoding="utf-8").splitlines()
    if not lines or lines[0].split("\t") != STEPS_HEADER:
        problems.append("steps.tsv header differs")
    records = defaultdict(list)
    for line in lines[1:]:
        fields = line.split("\t")
        if len(fields) != len(STEPS_HEADER):
            problems.append(f"steps.tsv: malformed record {line!r}")
            continue
        records[fields[0]].append(fields[1])
    for name in (*PROVENANCE, "phase2"):
        if records.get(name) != ["0"]:
            problems.append(f"step {name}: expected exactly one record with exit 0, found {records.get(name, [])}")
    if not onpod and len(records.get("adjudicate-onpod", [])) != 1:
        problems.append("step adjudicate-onpod: expected exactly one record")
    extra = set(records) - {*PROVENANCE, "phase2", "adjudicate-onpod"}
    if extra:
        problems.append(f"steps.tsv: unexpected steps {sorted(extra)}")
    return records


def chronology(session, stages, problems):
    recorded = session.get("stages")
    if not isinstance(recorded, dict) or list(recorded) != stages:
        problems.append(f"session stages {list(recorded) if isinstance(recorded, dict) else recorded} differ from "
                        f"the stages the decisions run {stages}")
        return
    times = [session.get("started_utc"), session.get("model_verified_utc"), *recorded.values(), session.get("ended_utc")]
    if not all(isinstance(t, str) and UTC.fullmatch(t) for t in times) or times != sorted(times):
        problems.append("session times missing, malformed or out of order")


def history_audit(rows, families, configs, n_layers, problems, label):
    """Every (word, configuration, arm) exactly once, rows bound to the family as run, results complete; nothing else.
    Returns whether the ledger is well formed enough to recompute decisions from."""
    if rows is None:
        problems.append(f"{label}: ledger missing")
        return False
    expected = {(f["word"], rules.config_key(c), a) for f in families for c in configs for a in rules.ARMS}
    by_word = {f["word"]: f for f in families}
    layers = probe_layers(n_layers)
    seen, malformed, n_problems = set(), 0, len(problems)
    for r in rows:
        if r["kind"] == "session":
            continue
        if r["kind"] != "history_arm":
            problems.append(f"{label}: unexpected row kind {r['kind']}")
            continue
        c = r["config"]
        try:
            key = (c["word"], rules.config_key(c), c["arm"])
        except (KeyError, TypeError, ValueError):
            problems.append(f"{label}: malformed configuration {c!r:.120}")
            continue
        if key in seen:
            problems.append(f"{label}: duplicate {key}")
        seen.add(key)
        if key not in expected:
            problems.append(f"{label}: unexpected {key}")
            continue
        if c.get("family_sha256") != digest(by_word[c["word"]]):
            problems.append(f"{label}: family digest differs for {key}")
        if c.get("bridge") != NEUTRAL:
            problems.append(f"{label}: neutral sentence differs for {key}")
        if c.get("probe_layers") != layers:
            problems.append(f"{label}: probe layers differ for {key}")
        if c.get("kind") == "masked_context" and (c.get("null_context") != NULL_CONTEXT
                                                  or c.get("span_tokens") != SPANS.get(c["word"])):
            problems.append(f"{label}: null context or span length differs for {key}")
        if not history_ok(r.get("result"), layers):
            malformed += 1
    if malformed:
        problems.append(f"{label}: {malformed} rows with incomplete or malformed results")
    missing = expected - seen
    if missing:
        problems.append(f"{label}: {len(missing)} expected rows missing")
    return len(problems) == n_problems


def screen_audit(rows, material, n_layers, problems):
    layers = rules.selection_layers(n_layers)
    want_fam = {(g, f["word"]): f for g in ("exploration", "validation_pool") for f in material[g]}
    seen_fam, seen_pre, malformed, n_problems = set(), set(), 0, len(problems)
    for r in rows:
        if r["kind"] == "session":
            continue
        c = r["config"]
        if r["kind"] == "screen_family":
            key = (c["group"], c["word"])
            if key in seen_fam or key not in want_fam or c.get("family_sha256") != digest(want_fam[key]):
                problems.append(f"screen: bad or duplicate family row {key}")
            seen_fam.add(key)
            malformed += not screen_family_ok(r.get("result"), layers)
        elif r["kind"] == "screen_prefix":
            key = (c["group"], c["word"], c["variant"])
            fam = want_fam.get(key[:2])
            if key in seen_pre or fam is None or c.get("prefix") != fam["prefixes"].get(key[2]) or c.get("neutral") != NEUTRAL:
                problems.append(f"screen: bad or duplicate prefix row {key}")
            seen_pre.add(key)
            malformed += not screen_prefix_ok(r.get("result"), layers)
        else:
            problems.append(f"screen: unexpected row kind {r['kind']}")
    if malformed:
        problems.append(f"screen: {malformed} rows with incomplete or malformed results")
    if seen_fam != set(want_fam) or seen_pre != {(g, w, v) for g, w in want_fam for v in rules.VARIANTS}:
        problems.append("screen: coverage incomplete")
    return len(problems) == n_problems


# ---------------------------------------------------------------------------------------------------- adjudication

def adjudicate(root, material_path, frozen, onpod):
    from olmo_profile import SPEC_32B
    problems, checks, info = [], {}, {}
    sdir = root / "session"
    material = load(material_path)
    session = load(sdir / "session.json")

    # freeze binding
    try:
        full = git("rev-parse", "--verify", f"{frozen}^{{commit}}").decode().strip()
    except subprocess.CalledProcessError:
        full = None
        problems.append(f"frozen commit {frozen} not found")
    info["frozen_commit"] = full
    if full:
        if session.get("commit") != full:
            problems.append("the session's commit is not the frozen commit")
        commit_txt = root / "commit.txt"
        if not commit_txt.exists() or commit_txt.read_text(encoding="utf-8").strip() != full:
            problems.append("commit.txt is not the frozen commit")
        for path in CODE:
            try:
                frozen_bytes = git("show", f"{full}:{path}")
            except subprocess.CalledProcessError:
                problems.append(f"{path} not found at the frozen commit")
                continue
            if lf((ROOT / path).read_bytes()) != lf(frozen_bytes):
                problems.append(f"{path} differs from the frozen commit: adjudicate from a checkout of that commit")
        try:
            at_commit = json.loads(git("show", f"{full}:{MATERIAL_PATH}").decode("utf-8"))
            if digest(at_commit) != session.get("material_sha256") or digest(material) != session.get("material_sha256"):
                problems.append("material digest differs from the frozen commit's")
        except subprocess.CalledProcessError:
            problems.append("material not found at the frozen commit")

    # roles lock at the frozen commit (v2): the session must have applied exactly that lock
    lock = None
    if full:
        try:
            lock = json.loads(git("show", f"{full}:{ROLES_LOCK_PATH}").decode("utf-8"))
        except subprocess.CalledProcessError:
            lock = None
    info["roles_lock"] = lock
    if session.get("roles_lock") != lock:
        problems.append("the session's roles lock differs from the frozen commit's")

    # files, model, tree, steps, provenance
    sums = sums_ok(root)
    if sums is False or (sums is None and not onpod):
        problems.append(f"SHA256SUMS {'missing' if sums is None else 'failed'}")
    model = session.get("model", {})
    if model.get("revision") != SPEC_32B["revision"] or model.get("files_sha256") != SPEC_32B["files"]:
        problems.append("model revision or file digests differ from SPEC_32B")
    if session.get("n_layers") != SPEC_32B["layers"]:
        problems.append("layer count differs from SPEC_32B")
    if session.get("tree_clean") is not True:
        problems.append("tree not clean at session start")
    if session.get("induction") != "masked_context" or session.get("null_context") != NULL_CONTEXT:
        problems.append("the session's induction or null context differs from v3's")
    if "disposition" not in session:
        problems.append("session did not record its disposition")
    records = step_records(root, onpod, problems)
    info["onpod_adjudication_exit"] = records.get("adjudicate-onpod")
    for name, file in PROVENANCE.items():
        if not (root / file).is_file() or not (root / file).read_text(encoding="utf-8").strip():
            problems.append(f"provenance file {file} missing or empty")

    # ledgers and decisions
    n_layers = SPEC_32B["layers"]
    screen_rows = ledger(sdir / "screen.jsonl")
    if screen_rows is None:
        problems.append("screen: ledger missing")
        screen_rows = []
    screen_ok = screen_audit(screen_rows, material, n_layers, problems)
    explore, validate = ledger(sdir / "explore.jsonl"), ledger(sdir / "validate.jsonl")
    screen = selected = judged = None
    roles = True
    stages = ["screen"]
    if screen_ok:
        screen = rules.eligibility(screen_rows, material["validation_order"], n_layers)
        checks["screen_decision"] = roundtrip(screen) == load(sdir / "screen-decision.json")
        roles = rules.roles_ok(screen, lock)
        checks["roles"] = roles == session.get("roles_ok")
        if roles and screen["enough_exploration"]:
            stages.append("explore")
            if history_audit(explore, families_for(material, screen["exploration"]),
                             rules.configurations(n_layers), n_layers, problems, "explore"):
                selected = rules.selection(explore, sorted(screen["exploration"]), n_layers, screen["calibration"])
                checks["selection"] = roundtrip(selected) == load(sdir / "selection.json")
        elif explore is not None:
            problems.append("explore: ledger present although the screen decision or the roles lock stops the session")
        runs_validation = selected is not None and selected["gate_passed"] and screen["enough_validation"]
        if runs_validation:
            stages.append("validate")
            if history_audit(validate, families_for(material, screen["validation"]),
                             [selected["selected"]["config"]], n_layers, problems, "validate"):
                judged = rules.verdict(validate, list(screen["validation"]), selected["selected"], screen["calibration"])
                checks["verdict"] = roundtrip(judged) == load(sdir / "verdict.json")
        elif validate is not None:
            problems.append("validate: ledger present although the decisions do not run validation")
        checks["disposition"] = rules.disposition(screen, selected, judged, roles=roles) == session.get("disposition")
        chronology(session, stages, problems)
    valid = not problems
    result = {**info, "valid": valid, "audit_problems": problems, "decision_checks": checks,
              "decisions_agree": bool(checks) and all(checks.values()),
              "disposition": rules.disposition(screen, selected, judged, valid=valid, roles=roles) if screen else "invalid"}
    result["passed"] = valid and result["decisions_agree"]
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("out", type=Path, help="attempt directory")
    parser.add_argument("material", type=Path)
    parser.add_argument("--frozen", required=True, help="the commit the addendum froze (or an authorized fault-repair commit)")
    parser.add_argument("--onpod", action="store_true")
    parser.add_argument("--name", default=None)
    args = parser.parse_args()
    name = args.name or ("adjudication-onpod.json" if args.onpod else "adjudication-offpod.json")
    try:
        result = adjudicate(args.out, args.material, args.frozen, args.onpod)
    except Exception as exc:  # unreadable or malformed input: the attempt is invalid, and the result says why
        result = {"valid": False, "audit_problems": [f"adjudication could not complete: {type(exc).__name__}: {exc}"],
                  "decision_checks": {}, "decisions_agree": False, "disposition": "invalid", "passed": False}
    (args.out / name).write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(result, indent=1))
    sys.exit(0 if result["passed"] else 1)


if __name__ == "__main__":
    main()
